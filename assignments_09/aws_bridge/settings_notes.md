Why is gradebook_token a SecureString parameter, while submission_threshold can be a String parameter?
The gradebook token is a secret credential, so it should be stored as a SecureString to protect it. The submission threshold is just a number that controls the alert, so it does not need the same level of protection.

Give one situation where it is useful that get_setting checks the environment variable before Parameter Store.
It is useful when running the application locally during development or testing. I can set environment variables with test values without needing to access AWS Parameter Store.

A teammate removes WithDecryption=True from your code. What happens when the alert reads gradebook_token, and why is this kind of bug hard to notice?
The gradebook token would be returned in encrypted form instead of plain text. This can be hard to notice because the code may run without errors, but the alert would fail when it tries to use the encrypted token.
