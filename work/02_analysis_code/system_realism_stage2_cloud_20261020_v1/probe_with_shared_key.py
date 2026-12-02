"""Repeat the read-only probe with the exact identity explicitly given by the user."""
import pathlib
import probe

IDENTITY = pathlib.Path('C:/Users/wuxianzhi/.ssh/id_ed25519_paratera_shared')

if __name__ == '__main__':
    if not IDENTITY.is_file():
        raise FileNotFoundError('User-specified identity file not found')
    probe.SSH = probe.SSH[:-1] + ['-o', 'IdentitiesOnly=yes', '-i', str(IDENTITY), probe.TARGET]
    probe.main()
