# Entrega — DevSecOps: despliegue seguro de una aplicación Flask con CI/CD

**Alumno:** Adrián Gil Mateos · 2º ASIR · S&S · Diciembre 2026

**Aplicación:** inventario de herramientas de ciberseguridad (Flask + SQLite), detrás de Caddy con HTTPS automático.

| | |
|---|---|
| Aplicación | <https://app.dogor.cat> |
| Comprobación de salud | <https://app.dogor.cat/health> |
| Repositorio | <https://github.com/adrinone/flask-devsecops> |
| Workflow | [.github/workflows/ci-cd.yml](.github/workflows/ci-cd.yml) |

> **Nota sobre el VPS:** el día del examen el VPS de OVH (sauron, Debian 13) quedó detenido y no arrancaba. La aplicación se desplegó en **mordor**, una instancia de Oracle Cloud (OCI) con **Ubuntu 24.04**, Docker y Docker Compose, acceso SSH por clave y el dominio `app.dogor.cat` apuntando a su IP.

## 1. URL del repositorio y copia en Drive

- Repositorio: <https://github.com/adrinone/flask-devsecops> (público).
- Los materiales elaborados (workflow, capturas y este `entrega.md`) están subidos también a la carpeta **examenes** de Google Drive.

## 2. Última ejecución en verde

- Ejecución #4, la del cambio de color (commit `e6365a8`): <https://github.com/adrinone/flask-devsecops/actions/runs/48777987476>
- Ejecuciones en verde de `main` (la primera de la lista es la última): <https://github.com/adrinone/flask-devsecops/actions/workflows/ci-cd.yml?query=branch%3Amain+is%3Asuccess>
- Todas las ejecuciones: <https://github.com/adrinone/flask-devsecops/actions>

Las 5 etapas están encadenadas con `needs`: **lint → test → build → scan → deploy**.

![Ejecución en verde con las 5 etapas](docs/capturas/P2_run1_verde_resumen.png)

## 3. Imagen en GHCR con la etiqueta del SHA

- Paquete: <https://github.com/adrinone/flask-devsecops/pkgs/container/flask-devsecops>
- Cada ejecución en `main` publica dos etiquetas: el SHA completo del commit y `latest`. Por ejemplo:
  - `ghcr.io/adrinone/flask-devsecops:3cae86822de522441860d99c182f592ace4168d4`
  - `ghcr.io/adrinone/flask-devsecops:latest`

![Paquete en GHCR con las etiquetas latest y SHA](docs/capturas/P2_ghcr_paquete_tags.png)

## 4. Prueba de despliegue

Cambio visible pedido: **un color que se vea claramente**. La cabecera pasa a una banda azul (`#0b5cad`) con el título en blanco, y los botones pasan a azul. El cambio se subió a `main` (commit `e6365a8`) y el pipeline lo llevó a producción sin tocar el servidor. Los datos (Nmap y Wireshark) se conservan porque están en el volumen `app_data`.

| Antes | Después |
|---|---|
| ![Antes](docs/capturas/P4_antes_app.png) | ![Después](docs/capturas/P4_despues_app.png) |

![Push del cambio](docs/capturas/P4_push_cambio_color.png)

El cambio sigue visible en <https://app.dogor.cat>.

## 5. Prueba de que el pipeline frena

Se cambió a propósito una prueba de pytest para que esperase `{"status": "roto"}` (commit `9886d3e`). La etapa **test** falló y **build, scan y deploy no se ejecutaron**. Producción siguió con la imagen anterior.

- Ejecución en rojo (#2): <https://github.com/adrinone/flask-devsecops/actions/runs/48776132693>
- Arreglo con `git revert` (#3, commit `32ddf7e`), en verde: <https://github.com/adrinone/flask-devsecops/actions/runs/48776609933>

![Ejecución en rojo, deploy sin ejecutar](docs/capturas/P2_run2_rojo_resumen.png)

![Fallo de pytest](docs/capturas/P2_run2_rojo_pytest.png)

![Arreglo en verde](docs/capturas/P2_run3_verde_resumen.png)

![Secuencia verde, rojo, verde](docs/capturas/P2_actions_lista_verde_rojo_verde.png)

## Seguridad integrada (DevSecOps)

| Tipo | Herramienta | Etapa | Qué comprueba |
|---|---|---|---|
| SAST (código) | Ruff con reglas S (Bandit) | lint | Código Python: inyección SQL, secretos en el código, llamadas peligrosas |
| SAST (contenedor) | Hadolint | lint | Buenas prácticas y seguridad del Dockerfile |
| Pruebas | pytest | test | Funcionamiento y rechazo de datos no válidos (400) |
| SCA / imagen | Trivy | scan | CVE del sistema y de las librerías de la imagen; falla con CRITICAL |
| Humo | curl a `/health` | deploy | Que la aplicación responde 200 tras desplegar |

Otras medidas:

- **Secretos:** `SSH_KEY`, `SSH_HOST` y `SSH_USER` como secrets del repositorio, nunca en el código. Llave SSH dedicada solo al despliegue.
- **Permisos mínimos:** `contents: read` global; `packages: write` solo en build.
- **Token de GHCR:** se pasa al VPS por stdin y se hace `docker logout` al terminar.
- **Contenedor:** usuario sin privilegios (UID 10001), sistema de ficheros de solo lectura, `cap_drop: ALL` y `no-new-privileges`.
- **HTTPS:** certificado de Let's Encrypt automático con Caddy, redirección HTTP→HTTPS, HSTS y cabeceras de seguridad.
- **Cortafuegos:** lista de seguridad de OCI e iptables (DOCKER-USER) solo con los puertos necesarios.
- **Sin trampas:** el workflow no contiene `continue-on-error`, `|| true` ni `exit-code: 0`.

![Secrets del repositorio](docs/capturas/P2_secrets.png)

![Comprobación de salud](docs/capturas/P1_health_200.png)

![Certificado de Let's Encrypt](docs/capturas/P1_certificado_letsencrypt.png)
