# Assignment 1: Twitter Stream

## About `twitterstream.py`

This script fetches live stream data from Twitter. It requires the `oauth2`
package, which is not included with the EnThought Python library.

To run the script, configure the required API credentials locally, then run:

```bash
python twitterstream.py
```

Do not commit API credentials to the repository.

## Getting credentials

1. Create a Twitter account if you do not already have one.
2. Visit [Twitter Developer Apps](https://dev.twitter.com/apps) and sign in.
3. Select **Create New App**.
4. Complete the form and accept the terms. If needed, provide a placeholder
   website.
5. Open the **API Keys** tab and find the **Your Access Token** section.
6. Select **Create My Access Token**. See the
   [OAuth authorization documentation](https://dev.twitter.com/docs/auth).
7. Configure the API key, API secret, access token, and access token secret
   locally in `twitterstream.py`. The original script uses variables similar
   to these:

   ```python
   api_key = "<Enter api key>"
   api_secret = "<Enter api secret>"
   access_token_key = "<Enter your access token key here>"
   access_token_secret = "<Enter your access token secret here>"
   ```

## Capturing stream output

Run the script and save its output:

```bash
python twitterstream.py > output.txt
```

Let it run for at least 3 minutes, then stop it with `Ctrl+C`. Keep
`output.txt` for later assignment problems and use your own captured data.
