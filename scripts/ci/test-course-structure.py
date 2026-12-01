#!/usr/bin/env python3
"""Reject broken registration, module order and lab layout."""
import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('structure', Path(__file__).with_name('check-course-structure.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
COURSE = yaml.safe_load((ROOT / 'astrona.yaml').read_text())
# The first lab and the first playground of the course stand in for all of
# them (the lab on the course image, not a Podman install lab).
INSTALL = module.INSTALL_ENVIRONMENTS.get(module.course_number(ROOT), set())
LAB = next(e['path'] for m in COURSE['modules'] for e in m['content'] if e['type'] == 'lab' and e['path'] not in INSTALL)
PLAYGROUND = str(sorted(ROOT.glob('sections/**/playground/config.yaml'))[0].parent.relative_to(ROOT))


class StructureTests(unittest.TestCase):
    """Each test breaks one rule in a copy of the course and expects the check to fail."""

    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        shutil.copy(ROOT / 'astrona.yaml', self.root)
        shutil.copytree(ROOT / 'sections', self.root / 'sections')
        self.lab = self.root / LAB

    def course(self):
        return yaml.safe_load((self.root / 'astrona.yaml').read_text())

    def save_course(self, course):
        (self.root / 'astrona.yaml').write_text(yaml.safe_dump(course, sort_keys=False))

    def content_of(self, course, path):
        return next(m['content'] for m in course['modules'] if any(e['path'] == path for e in m['content']))

    def config(self):
        return yaml.safe_load((self.lab / 'config.yaml').read_text())

    def save_config(self, config):
        (self.lab / 'config.yaml').write_text(yaml.safe_dump(config, sort_keys=False))

    def append(self, path, text='# local change\n'):
        with (self.root / path).open('a') as handle:
            handle.write(text)

    def test_valid(self):
        module.validate(self.root)

    def test_unregistered_lab(self):
        course = self.course()
        content = self.content_of(course, LAB)
        content[:] = [e for e in content if not e['path'].startswith(LAB)]
        self.save_course(course)
        with self.assertRaisesRegex(ValueError, 'lab registration mismatch'):
            module.validate(self.root)

    def test_question_must_precede_lab(self):
        course = self.course()
        content = self.content_of(course, LAB)
        question = next(e for e in content if e['path'] == LAB + '/question.md')
        content.remove(question)
        content.insert(0, question)
        self.save_course(course)
        with self.assertRaisesRegex(ValueError, 'question.md must immediately precede'):
            module.validate(self.root)

    def test_summary_must_end_module(self):
        course = self.course()
        content = self.content_of(course, LAB)
        summary = next(e for e in content if e['path'].endswith('-summary.md'))
        content.remove(summary)
        content.insert(1, summary)
        self.save_course(course)
        with self.assertRaisesRegex(ValueError, 'summary must be the last entry'):
            module.validate(self.root)

    def test_summary_needs_destroy_marker(self):
        summary = next((self.root / LAB).parents[1].glob('course-*-summary.md'))
        summary.write_text(summary.read_text().replace(module.DESTROY, ''))
        with self.assertRaisesRegex(ValueError, 'must end with'):
            module.validate(self.root)

    def test_testing_init_order(self):
        config = self.config()
        config['testing']['init'].reverse()
        self.save_config(config)
        with self.assertRaisesRegex(ValueError, 'testing.init'):
            module.validate(self.root)

    def test_edited_shared_file(self):
        self.append(LAB + '/testing/check.py')
        with self.assertRaisesRegex(ValueError, 'differs from scripts/ci/lab-files/check.py'):
            module.validate(self.root)

    def test_unlisted_grader(self):
        shutil.copy(next(self.lab.glob('validation/*.sh')), self.lab / 'validation/validate-extra.sh')
        with self.assertRaisesRegex(ValueError, 'validation/ files and config.yaml differ'):
            module.validate(self.root)

    def test_grader_without_points(self):
        config = self.config()
        del config['validation']['scripts'][0]['points']
        self.save_config(config)
        with self.assertRaisesRegex(ValueError, 'needs a description and points'):
            module.validate(self.root)

    def test_requirements_name_other_lab(self):
        path = self.lab / 'testing/requirements.json'
        name = self.config()['metadata']['name']
        path.write_text(path.read_text().replace(f'"{name}"', '"ats-000-lab-000-00-00"'))
        with self.assertRaisesRegex(ValueError, 'requirements.json needs'):
            module.validate(self.root)

    def test_missing_guard(self):
        (self.lab / 'validate.sh').write_text('#!/usr/bin/env bash\npython3 testing/check.py "$@"\n')
        with self.assertRaisesRegex(ValueError, 'guard'):
            module.validate(self.root)

    def test_missing_solution_page(self):
        (self.lab / 'solution.explained.md').unlink()
        with self.assertRaisesRegex(ValueError, 'solution.explained.md must exist'):
            module.validate(self.root)

    def test_long_lab_time(self):
        course = self.course()
        next(e for e in self.content_of(course, LAB) if e['path'] == LAB)['estimated_duration'] = '45m'
        self.save_course(course)
        with self.assertRaisesRegex(ValueError, 'estimated_duration'):
            module.validate(self.root)

    def test_stale_vm_script(self):
        self.append(LAB + '/bootstrap/setup.sh')
        with self.assertRaisesRegex(ValueError, 'stale'):
            module.validate(self.root)

    def test_stale_playground_script(self):
        self.append(PLAYGROUND + '/bootstrap/setup.sh')
        with self.assertRaisesRegex(ValueError, 'stale'):
            module.validate(self.root)

    def test_lab_uses_host_lifecycle(self):
        path = self.lab / 'config.yaml'
        path.write_text(path.read_text().replace('source: vm/verify-start.sh', 'source: testing/verify-start.sh'))
        with self.assertRaisesRegex(ValueError, 'testing.init must be'):
            module.validate(self.root)

    def test_edited_vm_helpers(self):
        self.append(PLAYGROUND + '/bootstrap/helpers.sh')
        with self.assertRaisesRegex(ValueError, 'differs from scripts/ci/lab-files/vm-helpers.sh'):
            module.validate(self.root)

    def test_second_base_image(self):
        config = self.config()
        config['runtime']['qemu'][0]['image']['source'] = 'https://example.com/other.qcow2'
        self.save_config(config)
        with self.assertRaisesRegex(ValueError, 'same qemu image'):
            module.validate(self.root)

    def test_install_lab_on_course_image(self):
        if not INSTALL:
            self.skipTest('this course has no Podman install lab')
        image = self.config()['runtime']['qemu'][0]['image']
        for environment in INSTALL:
            path = self.root / environment / 'config.yaml'
            config = yaml.safe_load(path.read_text())
            config['runtime']['qemu'][0]['image'] = image
            path.write_text(yaml.safe_dump(config, sort_keys=False))
        with self.assertRaisesRegex(ValueError, 'must not use the course image'):
            module.validate(self.root)


if __name__ == '__main__':
    unittest.main()
