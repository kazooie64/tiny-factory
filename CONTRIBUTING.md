# Contributing

Everyone is welcome to contribute. Bring small or large factory layouts, new ways to dispatch and review work, runner adapters, better estimates, or examples from outside software development.

For code and documentation changes, open a pull request from your fork. Describe the work order your change supports and how to reproduce its checks. The repository owner reviews changes before they merge to `main`. Use synthetic examples. For pricing changes, link the provider source and state the model ID, service tier, thresholds, and date checked.

For measured usage, use the skill's [opt-in sharing setup](tracker/README.md#record-a-run-from-the-skill) or [submit a token report](https://github.com/Kazooie64/tiny-factory/issues/new?template=token-usage.yml). The owner stages the CSV from your issue and reviews it before merging it into the [master tracker](tracker/master-token-usage.csv).

Open the simulator in a browser and exercise team sizing, model selection, and approval and revision. If you change the custom builder, generate the example in [the guide](docs/custom-factory.md) and open the result as well. If you change a skill or agent definition, check that its linked instructions and commands still work.
