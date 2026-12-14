#!/usr/bin/env bash
set -Eeuo pipefail

readonly APP_NAME="gpu-fanctl"
readonly INSTALL_DIR="/opt/gpu-fan-controller"
readonly CONFIG_DIR="/etc/gpu-fanctl"
readonly CONFIG_FILE="${CONFIG_DIR}/config.yaml"
readonly SERVICE_FILE="/etc/systemd/system/${APP_NAME}.service"

readonly SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly SOURCE_DAEMON="${SCRIPT_DIR}/daemon"
readonly SOURCE_SERVICE="${SCRIPT_DIR}/deploy/${APP_NAME}.service"

log() {
    echo "[${APP_NAME}] $*"
}

die() {
    echo "[${APP_NAME}] ERROR: $*" >&2
    exit 1
}

usage() {
    cat <<EOF
Usage: sudo ./install.sh [OPTION]

Options:
  --install       Install the application (default)
  --update        Update the installed application
  --uninstall     Remove the application, preserving configuration
  --help          Show this help message
EOF
}

check_requirements() {
    [[ "${EUID}" -eq 0 ]] || die "Run this script as root."

    command -v git >/dev/null 2>&1 || die "Git is required."
    command -v uv >/dev/null 2>&1 || die "uv is required."
    command -v systemctl >/dev/null 2>&1 || die "systemd is required."

    [[ -f "${SOURCE_DAEMON}/pyproject.toml" ]] \
        || die "Could not find daemon/pyproject.toml."

    [[ -f "${SOURCE_DAEMON}/uv.lock" ]] \
        || die "Could not find daemon/uv.lock."

    [[ -f "${SOURCE_SERVICE}" ]] \
        || die "Could not find ${SOURCE_SERVICE}."
}

get_source_info() {
    SOURCE_REMOTE="$(git -C "${SCRIPT_DIR}" remote get-url origin)" \
        || die "Could not determine the source repository remote."

    SOURCE_BRANCH="$(git -C "${SCRIPT_DIR}" branch --show-current)"

    [[ -n "${SOURCE_BRANCH}" ]] \
        || die "Source checkout is in detached HEAD state."

    if [[ -n "$(git -C "${SCRIPT_DIR}" status --porcelain)" ]]; then
        die "Source repository has uncommitted changes. Commit or stash them first."
    fi
}

prepare_installation() {
    log "Preparing installation..."

    mkdir -p "${CONFIG_DIR}"

    if [[ ! -d "${INSTALL_DIR}/.git" ]]; then
        if [[ -e "${INSTALL_DIR}" ]]; then
            die "${INSTALL_DIR} already exists and is not a Git repository."
        fi

        log "Cloning ${SOURCE_REMOTE}..."

        git clone --no-hardlinks --branch "${SOURCE_BRANCH}" \
            "${SCRIPT_DIR}" "${INSTALL_DIR}"

        git -C "${INSTALL_DIR}" remote set-url origin "${SOURCE_REMOTE}"
    else
        log "Existing installation found."

        local installed_remote
        installed_remote="$(git -C "${INSTALL_DIR}" remote get-url origin)"

        [[ "${installed_remote}" == "${SOURCE_REMOTE}" ]] \
            || die "Installed repository has a different remote."

        [[ "$(git -C "${INSTALL_DIR}" branch --show-current)" == "${SOURCE_BRANCH}" ]] \
            || die "Installed repository is on a different branch."
    fi
}

update_repository() {
    log "Fetching latest changes..."

    git -C "${INSTALL_DIR}" fetch origin "${SOURCE_BRANCH}"

    log "Updating application..."

    git -C "${INSTALL_DIR}" merge --ff-only "origin/${SOURCE_BRANCH}"
}

install_dependencies() {
    log "Installing Python dependencies..."

    cd "${INSTALL_DIR}/daemon"
    uv sync --frozen --no-dev
}

install_configuration() {
    if [[ ! -f "${CONFIG_FILE}" ]]; then
        log "Installing default configuration..."

        install -m 0640 \
            "${INSTALL_DIR}/daemon/config/default.yaml" \
            "${CONFIG_FILE}"
    else
        log "Preserving existing configuration."
    fi
}

install_service() {
    log "Installing systemd service..."

    install -m 0644 \
        "${INSTALL_DIR}/deploy/${APP_NAME}.service" \
        "${SERVICE_FILE}"

    systemctl daemon-reload
    systemctl enable "${APP_NAME}.service"
}

start_service() {
    log "Starting service..."

    systemctl restart "${APP_NAME}.service"

    if systemctl is-active --quiet "${APP_NAME}.service"; then
        log "Service is running."
    else
        systemctl status "${APP_NAME}.service" --no-pager || true
        die "Service failed to start. Check journalctl for details."
    fi
}

install_application() {
    get_source_info
    prepare_installation
    install_dependencies
    install_configuration
    install_service
    start_service

    log "Installation complete."
}

update_application() {
    get_source_info

    [[ -d "${INSTALL_DIR}/.git" ]] \
        || die "No installation found at ${INSTALL_DIR}."

    systemctl stop "${APP_NAME}.service"

    if ! update_repository; then
        log "Update failed. Attempting to restart the previous installation..."
        systemctl start "${APP_NAME}.service" || true
        die "Repository update failed."
    fi

    if ! install_dependencies; then
        log "Dependency installation failed. Restarting service..."
        systemctl start "${APP_NAME}.service" || true
        die "Dependency installation failed."
    fi

    install_service
    start_service

    log "Update complete."
}

uninstall_application() {
    log "Stopping and disabling service..."

    systemctl disable --now "${APP_NAME}.service" || true

    rm -f "${SERVICE_FILE}"
    systemctl daemon-reload
    systemctl reset-failed "${APP_NAME}.service" || true

    log "Removing application..."

    rm -rf "${INSTALL_DIR}"

    log "Uninstallation complete."
    log "Configuration was preserved at ${CONFIG_FILE}."
}

main() {
    local action="--install"

    if [[ $# -gt 1 ]]; then
        usage
        exit 1
    fi

    if [[ $# -eq 1 ]]; then
        action="$1"
    fi

    case "${action}" in
        --help)
            usage
            ;;
        --install)
            check_requirements
            install_application
            ;;
        --update)
            check_requirements
            update_application
            ;;
        --uninstall)
            [[ "${EUID}" -eq 0 ]] || die "Run this script as root."
            uninstall_application
            ;;
        *)
            usage
            die "Unknown option: ${action}"
            ;;
    esac
}

main "$@"
