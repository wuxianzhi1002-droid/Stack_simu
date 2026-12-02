"""Read-only inventory through the latest user-specified cloud SSH alias."""
import subprocess
import probe

CONFIG = 'C:/Users/wuxianzhi/paratera_config'
ALIAS = 'GPU-cloud4090'

if __name__ == '__main__':
    resolved = subprocess.check_output(['ssh', '-G', '-F', CONFIG, ALIAS], text=True)
    settings = dict(line.split(' ', 1) for line in resolved.splitlines() if ' ' in line)
    assert settings['hostname'] == '36.103.199.179'
    assert settings['user'] == 'ubuntu' and settings['port'] == '22'
    probe.TARGET = ALIAS
    probe.SSH = ['ssh', '-F', CONFIG, '-o', 'BatchMode=yes', '-o',
                 'PreferredAuthentications=publickey', '-o', 'PasswordAuthentication=no',
                 '-o', 'StrictHostKeyChecking=yes', '-o', 'ConnectTimeout=8',
                 '-o', 'ServerAliveInterval=10', '-o', 'ServerAliveCountMax=2', ALIAS]
    probe.main()
