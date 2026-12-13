"""Public sample validation and finite ordered derivation closure."""

from __future__ import annotations

import sys
import unittest
from dataclasses import replace
from typing import Any, cast

from xplane_fdau.acquisition import Derivation, DerivationInput, MeasurementSample, Normalization, validate_sample, validate_sample_closure
from xplane_fdau.acquisition.validation import _check_derivation_cycles
from xplane_fdau.bindings import validate_binding_catalog
from xplane_fdau.contracts import ContractShapeError, ContractValidationError

from .binding_catalog_support import catalog as binding_catalog
from .binding_support import algorithm, unit
from .measurement_catalog_support import catalog as measurement_catalog
from .raw_observation_support import uid
from .sample_validation_support import observation, pinned_sample, record_pin
from .test_binding_catalog_validation import compatible, measurement, reference
from .test_sample_lineage import array_mismatch, referenced


def derived(sample: MeasurementSample, *parents: MeasurementSample) -> MeasurementSample:
    inputs = tuple(DerivationInput(input_id=f"test.z{len(parents) - index}", sample_ref=record_pin(parent)) for index, parent in enumerate(parents))
    return replace(sample, derivation=Derivation(kind="algorithm", algorithm=algorithm(), inputs=inputs))


class SampleClosureTests(unittest.TestCase):
    def test_exact_references_and_unrelated_catalog_entries(self) -> None:
        selected = measurement(unit=unit())
        binding = compatible(selected)
        unused = replace(binding, definition_id="test.unused", measurement_ref=replace(reference(selected), definition_id="test.missing"))
        revised = replace(binding, definition_revision=2)
        measurements = measurement_catalog(definitions=(selected,))
        bindings = binding_catalog(definitions=(binding, revised, unused))
        sample = pinned_sample(selected, revised)
        self.assertIsNone(validate_sample(sample, measurements, bindings))
        self.assertIsNone(validate_sample_closure((sample,), (), measurements, bindings))
        with self.assertRaises(ContractValidationError) as caught:
            validate_binding_catalog(bindings, measurements)
        self.assertEqual("/definitions/2/measurement_ref", caught.exception.path)
        for field in ("measurement_ref", "binding_ref"):
            for change in (dict(definition_id="test.missing"), dict(definition_revision=10), dict(definition_hash="f" * 64)):
                invalid = replace(sample, **{field: replace(getattr(sample, field), **change)})
                with self.subTest(field=field, change=change), self.assertRaises(ContractValidationError) as caught:
                    validate_sample(invalid, measurements, bindings)
                self.assertEqual("/" + field + ("/definition_hash" if "definition_hash" in change else ""), caught.exception.path)
                self.assertEqual(sample.sample_id, caught.exception.identity)
                self.assertEqual(sample.contract_family, caught.exception.contract_family)
                self.assertIsNone(caught.exception.line)

    def test_shape_and_duplicate_ids_in_supplied_sequences(self) -> None:
        selected = measurement()
        binding = compatible(selected)
        sample = pinned_sample(selected, binding)
        raw = observation(binding.source)
        measurements = measurement_catalog(definitions=(selected,))
        bindings = binding_catalog(definitions=(binding,))
        for measurement_arg, binding_arg, kwargs, path in (
            ((), bindings, {}, "/measurement_catalog"),
            (measurements, (), {}, "/binding_catalog"),
            (measurements, bindings, {"observations": [raw]}, "/observations"),
            (measurements, bindings, {"parent_samples": (raw,)}, "/parent_samples/0"),
        ):
            with self.subTest(path=path):
                with self.assertRaises(ContractShapeError) as caught:
                    validate_sample(sample, cast(Any, measurement_arg), cast(Any, binding_arg), **cast(Any, kwargs))
                self.assertEqual(path, caught.exception.path)
                self.assertEqual(sample.sample_id, caught.exception.identity)
                self.assertEqual(sample.contract_family, caught.exception.contract_family)
        with self.assertRaises(ContractShapeError) as caught:
            validate_sample_closure((sample, cast(Any, raw)), (), measurements, bindings)
        self.assertEqual("/samples/1", caught.exception.path)
        with self.assertRaises(ContractValidationError) as caught:
            validate_sample(sample, measurements, bindings, observations=(raw, replace(raw, sequence=10)))
        self.assertEqual("/observations/1/observation_id", caught.exception.path)
        self.assertEqual(raw.observation_id, caught.exception.identity)
        with self.assertRaises(ContractValidationError) as caught:
            validate_sample(sample, measurements, bindings, parent_samples=(sample, replace(sample, sequence=10)))
        self.assertEqual("/parent_samples/1/sample_id", caught.exception.path)
        with self.assertRaises(ContractValidationError) as caught:
            validate_sample_closure((sample, replace(sample, sequence=10)), (), measurements, bindings)
        self.assertEqual("/samples/1/sample_id", caught.exception.path)

    def test_primary_mismatch_requires_a_declared_transform(self) -> None:
        sample, selected, binding = array_mismatch()
        with self.assertRaises(ContractValidationError) as caught:
            validate_sample(sample, measurement_catalog(definitions=(selected,)), binding_catalog(definitions=(binding,)))
        self.assertEqual("/observation_lineage/0/observation", caught.exception.path)
        sample, selected, binding = array_mismatch(transformed=True)
        self.assertIsNone(validate_sample(sample, measurement_catalog(definitions=(selected,)), binding_catalog(definitions=(binding,))))

    def test_parent_pin_order_and_normalization(self) -> None:
        selected = measurement(allowed_validity=("not_applicable", "unknown"))
        binding = compatible(selected)
        parent = pinned_sample(selected, binding, sample_id=uid(70))
        late = replace(parent, sample_id=uid(71))
        child = derived(pinned_sample(selected, binding), late, parent)
        args = (measurement_catalog(definitions=(selected,)), binding_catalog(definitions=(binding,)))
        self.assertIsNone(validate_sample(child, *args, parent_samples=(parent, late)))
        self.assertEqual(("test.z2", "test.z1"), tuple(item.input_id for item in cast(tuple[DerivationInput, ...], child.derivation.inputs)))
        for parents, path in (((), "/0/sample_ref"), ((late,), "/1/sample_ref"), ((parent, replace(late, sequence=11)), "/0/sample_ref/content_hash")):
            with self.subTest(path=path), self.assertRaises(ContractValidationError) as caught:
                validate_sample(child, *args, parent_samples=parents)
            self.assertEqual("/derivation/inputs" + path, caught.exception.path)
        absent = replace(late, normalization=Normalization(kind="absent", reason="not_applicable"), validity="not_applicable")
        with self.assertRaises(ContractValidationError) as caught:
            validate_sample(derived(child, absent), *args, parent_samples=(absent,))
        self.assertEqual("/derivation/inputs/0/sample_ref", caught.exception.path)

    def test_closure_checks_parent_catalog_and_uses_original_indices(self) -> None:
        selected = measurement(unit=unit())
        binding = compatible(selected)
        incompatible = replace(binding, definition_revision=2, source=replace(binding.source, native_unit=measurement().unit))
        parent = pinned_sample(selected, incompatible, sample_id=uid(80), sequence=1)
        child = derived(pinned_sample(selected, binding, sequence=2), parent)
        args = (measurement_catalog(definitions=(selected,)), binding_catalog(definitions=(binding, incompatible)))
        self.assertIsNone(validate_sample(child, *args, parent_samples=(parent,)))
        with self.assertRaises(ContractValidationError) as caught:
            validate_sample_closure((child, parent), (), *args)
        self.assertEqual("/samples/1/binding_ref", caught.exception.path)
        self.assertEqual(parent.sample_id, caught.exception.identity)
        raw = observation(binding.source)
        bad_pin = replace(parent, observation_lineage=(referenced(raw),), binding_ref=reference(binding))
        broken_child = derived(child, bad_pin)
        self.assertIsNone(validate_sample(broken_child, *args, parent_samples=(bad_pin,)))
        with self.assertRaises(ContractValidationError) as caught:
            validate_sample_closure((broken_child, bad_pin), (), *args)
        self.assertEqual("/samples/1/observation_lineage/0/observation_ref", caught.exception.path)
        first = replace(parent, binding_ref=reference(binding), sequence=0, measurement_ref=replace(reference(selected), definition_hash="f" * 64))
        second = replace(child, binding_ref=replace(reference(binding), definition_hash="e" * 64))
        with self.assertRaises(ContractValidationError) as caught:
            validate_sample_closure((second, first), (), *args)
        self.assertEqual("/samples/1/measurement_ref/definition_hash", caught.exception.path)

    def test_deep_chain_shared_ancestor_and_exact_cycle_edge(self) -> None:
        selected = measurement()
        binding = compatible(selected)
        depth = sys.getrecursionlimit() + 10
        root = pinned_sample(selected, binding, sequence=depth)
        chain = [root]
        for position in range(1, depth):
            node = replace(root, sample_id=uid(position + 100), sequence=depth - position)
            chain.append(derived(node, chain[-1]))
        # Canonical sequence order starts traversal at the leaf.
        leaf = derived(replace(root, sample_id=uid(depth + 100), sequence=0), chain[-1], root)
        args = (measurement_catalog(definitions=(selected,)), binding_catalog(definitions=(binding,)))
        self.assertIsNone(validate_sample_closure((leaf, *reversed(chain)), (), *args))
        first, second = chain[:2]
        nodes = {first.sample_id: (9, first), second.sample_id: (3, second)}
        edges = {first.sample_id: (second.sample_id,), second.sample_id: (first.sample_id,)}
        with self.assertRaises(ContractValidationError) as caught:
            _check_derivation_cycles(nodes, edges)
        self.assertEqual("/samples/3/derivation/inputs/0/sample_ref", caught.exception.path)
        self.assertEqual(second.sample_id, caught.exception.identity)
