"""Check Haiku orchestration without installing packages or compiling libraries."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class HaikuBuildTests(unittest.TestCase):
    def run_build(self, failure="", install_failure=False, stale_makefiles=False):
        with tempfile.TemporaryDirectory(prefix="haiku build ") as tmp:
            workspace = Path(tmp)
            prefix = workspace / "GNUstep"
            makefiles = prefix / "System/Library/Makefiles"
            makefiles.mkdir(parents=True)
            (makefiles / "GNUstep.sh").write_text(
                'unset LIBRARY_PATH\n')
            log = workspace / "commands"
            bin_dir = workspace / "bin"
            bin_dir.mkdir()
            probe = '''#!/bin/sh
printf '%s:%s:%s\\n' "${PWD##*/}" "${0##*/}" "$*" >> "$BUILD_LOG"
if [ "${PWD##*/}" = tools-make ] && [ "${0##*/}" != cmake ] \\
    && [ -n "${GNUSTEP_MAKEFILES:-}" ]; then
    echo "Bootstrap inherited an installed Makefiles path" >&2
    exit 31
fi
if [ "${PWD##*/}" = "$FAIL_COMPONENT" ]; then
    if [ "$FAIL_INSTALL" = yes ]; then
        case " $* " in *" install "*) exit 23 ;; esac
    elif [ "${0##*/}" = configure ]; then
        exit 23
    fi
fi
'''
            for name in ("make", "cmake"):
                executable = bin_dir / name
                executable.write_text(probe)
                executable.chmod(0o755)
            for name in ("tools-make", "libobjc2", "libs-base", "libs-gui", "libs-back"):
                source = workspace / name
                source.mkdir()
                configure = source / "configure"
                configure.write_text(probe)
                configure.chmod(0o755)
            env = dict(os.environ, PATH=str(bin_dir) + os.pathsep + os.environ["PATH"],
                       MAKE="make", GNUSTEP_ROOT=str(prefix), JOBS="3",
                       BUILD_LOG=str(log), FAIL_COMPONENT=failure,
                       FAIL_INSTALL="yes" if install_failure else "no")
            env.pop("GNUSTEP_CONFIG_FILE", None)
            if stale_makefiles:
                env["GNUSTEP_MAKEFILES"] = str(workspace / "removed/Makefiles")
            result = subprocess.run(
                [str(ROOT / "gnustep"), "build", "--os", "haiku"],
                env=dict(env, GNUSTEP_WORKSPACE_ROOT=str(workspace)),
                capture_output=True, text=True)
            self.assertTrue(log.exists(), str(result.returncode) + result.stdout + result.stderr)
            return result, log.read_text().splitlines()

    def test_full_build_sequence(self):
        result, commands = self.run_build()
        self.assertEqual(result.returncode, 0, result.stderr)
        configurations = [line.split(":", 2) for line in commands
                          if ":configure:" in line]
        self.assertEqual([line[0] for line in configurations],
                         ["tools-make", "libs-base", "libs-gui", "libs-back"])
        self.assertIn("--enable-server=haiku --enable-graphics=cairo", commands[-3])
        self.assertEqual(sum(":make:" in line
                             and "install" in line.split(":", 2)[2].split()
                             for line in commands), 4)
        self.assertTrue(any(":cmake:--install " in line for line in commands))
        self.assertTrue(all("GNUSTEP_INSTALLATION_DOMAIN=SYSTEM" in line
                            for line in commands
                            if ":make:" in line and line.startswith("libs-")
                            and "install" in line.split(":", 2)[2].split()))
        base_config = next(line for line in commands
                           if line.startswith("libs-base:configure:"))
        self.assertIn("--with-installation-domain=SYSTEM", base_config)
        self.assertIn("--enable-icu", base_config)

    def test_bootstrap_ignores_stale_makefiles_environment(self):
        result, commands = self.run_build(stale_makefiles=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(any(line.startswith("tools-make:make:")
                            and "install" in line.split(":", 2)[2].split()
                            for line in commands))
        self.assertTrue(all("GNUSTEP_MAKEFILES=" in line
                            and "/tools-make" in line
                            for line in commands
                            if line.startswith("tools-make:make:")))

    def test_configure_failure_stops_before_later_components(self):
        result, commands = self.run_build("libs-base")
        self.assertEqual(result.returncode, 23)
        self.assertTrue(commands[-1].startswith("libs-base:configure:"))
        self.assertFalse(any(line.startswith("libs-gui:") for line in commands))

    def test_install_failure_stops_before_later_components(self):
        result, commands = self.run_build("libs-gui", install_failure=True)
        self.assertEqual(result.returncode, 23)
        self.assertTrue(commands[-1].startswith("libs-gui:make:"))
        self.assertIn("install", commands[-1].split(":", 2)[2].split())
        self.assertFalse(any(line.startswith("libs-back:") for line in commands))
        self.assertNotIn("Done.", result.stdout)

    def test_dependency_failure_propagates(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkgman = Path(tmp) / "pkgman"
            pkgman.write_text("#!/bin/sh\nexit 19\n")
            pkgman.chmod(0o755)
            result = subprocess.run(
                [str(ROOT / "scripts/dependencies/haiku/any/default")],
                env=dict(os.environ, PATH=tmp + os.pathsep + os.environ["PATH"]),
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 19)
            self.assertNotIn("Done.", result.stdout)
