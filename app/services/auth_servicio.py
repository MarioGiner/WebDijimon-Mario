"""Servicio de autenticación.

De momento solo contiene el cálculo y la comprobación del hash de contraseñas.
Más adelante aquí irán el login, el registro y el cierre de sesión.

Se usa hashlib.scrypt (biblioteca estándar): no añade dependencias.
Formato guardado en usuario.hash_password (cabe en String(255)):

    scrypt$<n>$<r>$<p>$<sal_hex>$<hash_hex>

Guardar los parámetros junto al hash permite cambiarlos en el futuro
sin invalidar las contraseñas ya guardadas.
"""

import hashlib
import hmac
import secrets

# Parámetros de scrypt (valores recomendados para uso interactivo; ~16 MB de RAM)
_N = 2**14
_R = 8
_P = 1
_LONGITUD_HASH = 64
_LONGITUD_SAL = 16

LONGITUD_MINIMA_PASSWORD = 8


def generar_hash(password: str) -> str:
    """Devuelve el hash de `password` con una sal aleatoria, listo para guardar en la BD."""
    sal = secrets.token_bytes(_LONGITUD_SAL)
    clave = hashlib.scrypt(
        password.encode("utf-8"), salt=sal, n=_N, r=_R, p=_P, dklen=_LONGITUD_HASH
    )
    return f"scrypt${_N}${_R}${_P}${sal.hex()}${clave.hex()}"


def verificar_password(password: str, hash_guardado: str) -> bool:
    """Comprueba si `password` corresponde a `hash_guardado`.

    Devuelve False (sin lanzar excepción) si el hash guardado tiene un formato inválido.
    """
    try:
        algoritmo, n, r, p, sal_hex, clave_hex = hash_guardado.split("$")
        if algoritmo != "scrypt":
            return False
        clave_esperada = bytes.fromhex(clave_hex)
        clave = hashlib.scrypt(
            password.encode("utf-8"),
            salt=bytes.fromhex(sal_hex),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(clave_esperada),
        )
    except ValueError:
        return False
    # compare_digest tarda lo mismo acierte o falle (evita ataques por tiempo)
    return hmac.compare_digest(clave, clave_esperada)
