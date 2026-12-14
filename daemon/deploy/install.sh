
#!/usr/bin/env bash
set -Eeuo pipefail

readonly APP_NAME="gpu-fanctl"
readonly INSTALL_DIR="/opt/gpu-fan-controller"
readonly CONFIG_DIR="/etc/gpu-fanctl"
readonly CONFIG_FILE="${CONFIG_DIR}/config.yaml"
readonly SERVICE_FILE="/etc/systemd/system/${APP_NAME}.service"

readonly SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly DAEMON_DIR="${INSTALL_DIR}/daemon"
readonly SOURCE_SERVICE="${SCRIPT_DIR}/deploy/${APP_NAME}.service"

log() {
    echo "[${APP_NAME}] $*"
}

die() {
    echo "[${APP_NAME}] ERROR: $*" >&2
    exit 1
}

check_requirements() {
    [[ "${EUID}" -eq 0 ]] || die "Run this script as root (sudo)."

    [[ -f "${SCRIPT_DIR}/daemon/pyproject.toml" ]] \
        || die "Could not find daemon/pyproject.toml."

    [[ -f "${SCRIPT_DIR}/daemon/uv.lock" ]] \
        || die "Could not find daemon/uv.lock."

    [[ -f "${SOURCE_SERVICE}" ]] \
        || die "Could not find ${SOURCE_SERVICE}."

    command -v uv >/dev/null 2>&1 \
        || die "uv is not installed. Install uv before continuing."

    command -v systemctl >/dev/null 2>&1 \
        || die "systemd is not available."
}

install_application() {
    log "Preparing installation directories..."

    mkdir -p "${INSTALL_DIR}" "${CONFIG_DIR}"

    log "Installing application files..."

    # Keep the repository checkout as the installation source.
    # This avoids copying files and preserves the Git repository.
    if [[ "${SCRIPT_DIR}" != "${INSTALL_DIR}" ]]; then
        if [[ -d "${INSTALL_DIR}/.git" ]]; then
            die "An existing installation was found at ${INSTALL_DIR}. Run the installer from that checkout."
        fi

        if [[ -d "${INSTALL_DIR}" ]] && [[ -n "$(ls -A "${INSTALL_DIR}")" ]]; then
            die "${INSTALL_DIR} already exists and is not an empty directory."
        fi

        rmdir "${INSTALL_DIR}" 2>/dev/null || true
        ln -s "${SCRIPT_DIR}" "${INSTALL_DIR}"
    fi

    log "Installing Python dependencies..."

    cd "${DAEMON_DIR}"
    uv sync --frozen --no-dev

    log "Installing configuration..."

    if [[ ! -f "${CONFIG_FILE}" ]]; then
        install -m 0640 \
            "${DAEMON_DIR}/config/default.yaml" \
            "${CONFIG_FILE}"
        log "Created default configuration at ${CONFIG_FILE}."
    else
        log "Existing configuration preserved."
    fi

    log "Installing systemd service..."

    install -m 0644 "${SOURCE_SERVICE}" "${SERVICE_FILE}"

    systemctl daemon-reload
    systemctl enable "${APP_NAME}.service"
}

start_service() {
    log "Starting service..."

    systemctl restart "${APP_NAME}.service"

    sleep 2

    if systemctl is-active --quiet "${APP_NAME}.service"; then
        log "Service started successfully."
    else
        systemctl status "${APP_NAME}.service" --no-pager || true
        die "Service failed to start. Check journalctl for details."
    fi
}

main() {
    check_requirements
    install_application
    start_service

    log "Installation complete."
    log "View logs with: journalctl -u ${APP_NAME} -f"
}

main "$@"
