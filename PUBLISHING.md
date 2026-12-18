# Working with this repository

Canonical remote:

https://github.com/archie-projects/DTS-Audio-Linux-Port.git

GitHub CLI is not required. Use ordinary Git.

## Clone

```bash
git clone https://github.com/archie-projects/DTS-Audio-Linux-Port.git
cd DTS-Audio-Linux-Port
```

## Push your changes

```bash
git status
git add -A
git commit -m "Describe your change"
git push
```

Git authentication is still required for pushes. Use an existing credential manager / token over HTTPS, or configure an SSH key. Your normal GitHub account password is not accepted as an HTTPS Git password. Never paste a token into scripts, commands or committed files.

To switch an existing clone to SSH:

```bash
git remote set-url origin git@github.com:archie-projects/DTS-Audio-Linux-Port.git
```

## Verify

```bash
git remote -v
git branch --show-current
```

The main branch is main. Keep all Windows OEM driver files and extracted binaries out of commits; the build/ directory is ignored.
