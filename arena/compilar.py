# Receta para `compilar()` de medir/arena.py. Las tres constantes van con las demás etiquetas, al principio del fichero.
SANGRIA_TAG = 'v0.1.0'
BLOOD_VERSION = '0.0.21'
BLOOD_SHA256 = '6e9ab48ee402bbec2d22ac5fcf414ab01d2fe5faec5a52c6204df1d299245f5a'  # blood-0.0.21-macos-arm64.tar.gz

    # Sangría: motor propio en Blood, sin dependencias; su binario ya es el adaptador. Se compila con el Blood oficial (binario
    # de sus releases, SHA-256 fijado) dentro de lectores/blood, con su caché también ahí (HOME), y el clang de Xcode. No deja nada fuera de lectores/.
    dir_sangria, dir_blood = os.path.join(LECT, 'sangria'), os.path.join(LECT, 'blood', BLOOD_VERSION)
    tar_blood = f'blood-{BLOOD_VERSION}-macos-arm64.tar.gz'
    trabajos.append(('sangria', ['sh', '-ec', f'''
        if [ ! -x {shlex.quote(dir_blood)}/blood ]; then
            mkdir -p {shlex.quote(dir_blood)}/casa && cd {shlex.quote(dir_blood)}
            curl -fsSLO https://github.com/anomalyco/blood/releases/download/v{BLOOD_VERSION}/{tar_blood}
            echo "{BLOOD_SHA256}  {tar_blood}" | shasum -a 256 -c - >/dev/null
            tar -xzf {tar_blood} && rm {tar_blood}
        fi
        rm -rf {shlex.quote(dir_sangria)}
        git clone -q --depth 1 --branch {SANGRIA_TAG} https://github.com/Nsttt/sangria.git {shlex.quote(dir_sangria)}
        cd {shlex.quote(dir_sangria)}
        HOME={shlex.quote(dir_blood)}/casa BLOOD_TOOLCHAIN=local {shlex.quote(dir_blood)}/blood build app.main --opt 3 -o {shlex.quote(os.path.join(BIN, 'sangria'))}
    ''']))
