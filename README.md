# GNUstep scripts

The purpose of these scripts is to simplify GNUstep installation and dependency management.  

## Usage:

* Make sure that the tools-scripts directory is in the same directory as make, base, gui & back.
  (if you are using SVN this should be done already)
* Run repository and build helper commands from the directory above
  `tools-scripts`, where the GNUstep repositories live.
* Type, for example, `./tools-scripts/gnustep clang-build` to configure and
  build using clang.
* Platform actions (`setup`, `dependencies`, `build`, and `post-install`)
  select the workspace automatically and can be invoked from any directory.
* The `whitespace-cleanup`, `process-files`, and `cleanup` commands should be
  executed inside the repository they operate on.

The platform-specific setup and build scripts are invoked through one entry point:

```
./tools-scripts/gnustep setup
./tools-scripts/gnustep dependencies
./tools-scripts/gnustep build
./tools-scripts/gnustep post-install
```

The host operating system and architecture are detected automatically. Use `--os`,
`--arch`, or `--toolchain` to override detection, and `./tools-scripts/gnustep list`
to see all available implementations. For example, an MSYS2 clang build can be
selected with:

```
./tools-scripts/gnustep build --os windows --arch x86_64 --toolchain clang
```

Platform actions run from the parent of `tools-scripts`, where the GNUstep
repositories normally live. Set `GNUSTEP_WORKSPACE_ROOT` to use another
workspace directory.

Platform implementations are organized beneath
`scripts/<action>/<os>/<architecture>/<toolchain>`. A platform-independent
architecture or toolchain is named `any` or `default`, respectively.

All other commands are organized by purpose under `scripts/commands` and are
also invoked through `gnustep`. For example:

```
./tools-scripts/gnustep clone-essential-repos
./tools-scripts/gnustep update
./tools-scripts/gnustep build-all
./tools-scripts/gnustep windows-package MyApplication.app
```

Run `./tools-scripts/gnustep list` to see every platform implementation and
command. Some commonly used commands are:
---
* clang-build - Build GNUstep using clang
* compile-all - Build GNUstep.  With no options it will build using gcc and the built in runtime.
* windows-package - packages a GNUstep application so that it can run WITHOUT having GNUstep installed
* clone-essential-repos - clone or update the essential repos over SSH
* clone-all-repos - clone or update all listed repos over SSH
* update - update GNUstep over SSH, then build and install it.
* build-all (or all) - run update, then build and install the remaining
  libraries, tools, and applications, including apps-dock. Optional compiler
  arguments are passed to update.
* clone-*-https - explicitly use HTTPS instead of SSH for cloning and updating

The full builds (`compile-all` and `compile-all-opal`, including the `update`
and `build-all` workflows) install Darkness from `plugins-themes` into the
system theme directory. This does not change the selected theme.

The default repository commands and development installer require a GitHub SSH
key. Existing checkouts are updated using the selected transport regardless of
their configured origin URL.
* whitespace-cleanup - cleanup one file
* process-files - run the specified command on the current files that have been changed.
* cleanup - whitespace cleanup and, likely, other cleanups to be done on currently changed files.
* clean - run `make clean` in every Git repository directly inside the GNUstep
  workspace, preserving source edits and configuration. Can be invoked from any
  directory; honors `GNUSTEP_WORKSPACE_ROOT` and `MAKE`. Repositories without a
  makefile are skipped. Continues after failures and exits with a failure status
  if any repository could not be cleaned. Run `./tools-scripts/gnustep clean`.



Install GNUstep environment in one go
===

The main script `gnustep-web-install` is a bit lighter than the `gnustep-web-install-dev`
script described later. It is _still_ making a _lot_ of assumptions about your machine
being reasonably clean, and it may change your setup in an unexpected way. You're recommended
to run it on an empty machine you're happy to reinstall later: other use of this one-step
script is not recommended at this time.

The main difference is that it will not expect you to have SSH set up with private keys
known to GitHub.

Assume an empty development VM, i.e. Linux, OpenBSD, you name it:

```
mkdir ~/gnustep
cd ~/gnustep
```

with curl already installed:
```
curl -fsSL > gnustep-web-install https://raw.githubusercontent.com/gnustep/tools-scripts/refs/heads/master/gnustep-web-install
```
or on OpenBSD with ftp:
```
ftp -o gnustep-web-install https://raw.githubusercontent.com/gnustep/tools-scripts/refs/heads/master/gnustep-web-install
```

Review what the script is doing, and you may visit the other scripts it's fetching and installing. Once you're confident, it's good to go:

If you're on OpenBSD, the default invocation of ./gnustep-web-install will build with gcc against gcc libobjc.
If you want to build against libobjc2 with ARC support, before going on export WITH_ARC=yes environment variable.

```
chmod 755 gnustep-web-install
./gnustep-web-install
```

Go grab a coffee, and wait a bit.

Once it finished, source GNUstep.sh and start developing:

. /usr/GNUstep/System/Library/Makefiles/GNUstep.sh


Please report any bugs you find with this set of scripts.

Install GNUstep dev environment
===

For the HTTPS installer, download the standalone top-level script, review it,
and run it from the directory where you want the `gnustep` workspace created.
Git and curl must already be installed.

```
curl -fsSLO https://raw.githubusercontent.com/gnustep/tools-scripts/master/gnustep-web-install
sh gnustep-web-install
```

The standalone script retrieves the installer from this repository. Inside an
existing checkout, it uses the local installer instead.

 * use ssh-agent forwarding, or have your key for GitHub locally on your dev machine and
   start ssh-agent locally.
 * have sudo configured, you may or may not want to use NOPASSWD
 * have the SSH key from GitHub accepted

Assume an empty development VM, i.e. Linux, OpenBSD, you name it:

```
mkdir ~/gnustep
cd ~/gnustep
git clone https://github.com/gnustep/tools-scripts.git
```

Review the commands before running the development installer. Once you're
confident, it's good to go:

If you're on OpenBSD, the default invocation will build with gcc against gcc libobjc.
If you want to build against libobjc2 with ARC support, before going on export WITH_ARC=yes environment variable.

```
./tools-scripts/gnustep gnustep-web-install-dev
```

Go grab a coffee, and wait a bit.

Once it finished, source GNUstep.sh and start developing:

. /usr/GNUstep/System/Library/Makefiles/GNUstep.sh


Run the dispatcher regression tests without installing or building GNUstep:

```
python3 -m unittest discover -s tests -v
```

Please report any bugs you find with this set of scripts.

Thank you... GC
