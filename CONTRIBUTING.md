# Contributing to CUEFORM

For a bug report, include the app version, operating system, steps to reproduce, expected result and actual result. A test using Afterglow or a short synthetic signal is ideal. Keep private recordings, saved analyses, account details, paths, credentials and personal information out of public issues and pull requests.

## Before submitting code or assets

Read the [CUEFORM Software License](LICENSE), especially sections 4 and 6. You keep copyright. By intentionally submitting a contribution for inclusion you license it under the project terms and grant Daniel Kilgore a worldwide, perpetual, irrevocable, nonexclusive, royalty-free license to use, reproduce, modify, display, distribute, sublicense and commercialize it in CUEFORM and derivatives, including future releases under different terms. A separate written agreement takes precedence where it differs.

Submit changes only if you can grant those rights, including any required employer permission. Identify third-party dependencies and their licenses. Discuss incompatible terms or separate arrangements before submitting. If you prefer to report a problem without contributing code, an ordinary issue report is welcome.

## Sending a change

1. Fork on GitHub, create a branch and keep the change focused. Use the [source installation](README.md#optional-source-installation) for local testing.
2. Run `python -B -m unittest discover -s tests` with the project dependencies installed. Describe manual checks, including Windows or macOS and any relevant theme. For desktop changes see [packaging and smoke tests](desktop/README.md).
3. Open a pull request explaining the change and any limitations. Omit builds, local profiles, provider credentials and sample media from your computer.

The license permits contributions through GitHub. Separate distribution of the application requires written permission. See the [branding policy](TRADEMARKS.md).
