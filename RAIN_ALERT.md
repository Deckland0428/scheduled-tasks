# Rain alert exercise (#276)

This adapts the App Brewery `scheduled-tasks` template from birthday email to a 12-hour rain alert. It checks OpenWeather's next four three-hour forecasts and sends a Twilio SMS when a weather condition indicates precipitation. The `Test Setup` workflow checks code and the live forecast without texting anyone.

## Set up the fork

1. Fork [appbrewery/scheduled-tasks](https://github.com/appbrewery/scheduled-tasks) in the GitHub account where the workflow will run.
2. Replace the fork's `main.py`, `requirements.txt`, `.github/workflows/scheduled.yml`, and `.github/workflows/test.yml` with the files here. Add the `tests/test_main.py` file. The original birthday files are unused and can be deleted.
3. Review the workflows, then enable Actions in the fork. GitHub disables scheduled workflows in new public forks by default.
4. In **Settings → Secrets and variables → Actions**, add these repository secrets:

   | Name | Value |
   | --- | --- |
   | `OWM_API_KEY` | OpenWeather API key with 5 day / 3 hour forecast access |
   | `LATITUDE`, `LONGITUDE` | Decimal coordinates for the alert location |
   | `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` | Twilio credentials |
   | `TWILIO_FROM_NUMBER` | Twilio sending number in E.164 form |
   | `ALERT_TO_NUMBER` | Verified recipient number in E.164 form |

5. In **Actions**, run **Test Setup**. It checks secret presence, unit tests, and an actual OpenWeather response; it does not send an SMS.
6. Run **Rain Alert** manually. Its default `dry_run=true` checks the live forecast without SMS. Set `dry_run=false` to allow an SMS when precipitation is forecast. A successful run on a dry day correctly sends no text.
7. Adjust the cron in `scheduled.yml` for the alert location. Scheduled runs always allow an SMS when precipitation is forecast. Review Twilio charges and the recipient before leaving it enabled.

The weather request uses OpenWeather's [5 day / 3 hour forecast API](https://openweathermap.org/api/forecast5). Twilio trial accounts can send only to [verified recipients](https://www.twilio.com/docs/messaging/quickstart). Scheduled workflows run from GitHub's default branch; inactive public repositories may have their schedule disabled after 60 days according to [GitHub's workflow guidance](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows).
