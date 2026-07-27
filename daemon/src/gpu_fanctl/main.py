from gpu_fanctl.config import load_config


def main() -> None:
    config = load_config()

    print(config)
    print(config.policy.profile)
    print(config.profiles[config.policy.profile].curve)


if __name__ == "__main__":
    main()