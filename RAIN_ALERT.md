# Rain alert exercise (#276)

This adapts the App Brewery `scheduled-tasks` template from birthday email to a 12-hour rain alert. It checks OpenWeather's next four three-hour forecasts. The GitHub workflows in this free-trial setup check the forecast without sending SMS; the script can send a custom Twilio SMS later with a capable sender and private credentials.

## Set up the fork

1. Fork [appbrewery/scheduled-tasks](https://github.com/appbrewery/scheduled-tasks) in the GitHub account where the workflow will run.
2. Replace the fork's `main.py`, `requirements.txt`, `.github/workflows/scheduled.yml`, and `.github/workflows/test.yml` with the files here. Add the `tests/test_main.py` file. The original birthday files are unused and can be deleted.
3. Review the workflows, then enable Actions in the fork. GitHub disables scheduled workflows in new public forks by default.
4. In **Settings → Secrets and variables → Actions**, add only these weather secrets:

   | Name | Value |
   | --- | --- |
   | `OWM_API_KEY` | OpenWeather API key with 5 day / 3 hour forecast access |
   | `LATITUDE`, `LONGITUDE` | Decimal coordinates for the alert location. For Bonita Springs, use the public city centroid `26.3559`, `-81.7866` as an approximate starting point. |

5. In **Actions**, run **Test Setup**. It checks the weather secrets, unit tests, and an actual OpenWeather response; it does not send an SMS.
6. Run **Rain Alert** manually with its default `dry_run=true`. It checks the live forecast without SMS. Keep this option on for the free-trial setup.
7. Adjust the cron in `scheduled.yml` for the alert location. Scheduled runs are forced to dry-run. Do not add Twilio auth tokens or phone numbers to this GitHub repository. If you later use a sender that supports custom text, run `main.py` locally with Twilio environment variables kept private.

The Bonita Springs coordinates are the rounded [2026 U.S. Census city centroid](https://tigerweb.geo.census.gov/tigerwebmain/Files/acs26/tigerweb_acs26_incplace_fl.html), not a home or street location. For a different forecast area, replace them with the desired approximate coordinates.

The weather request uses OpenWeather's [5 day / 3 hour forecast API](https://openweathermap.org/api/forecast5). [Twilio's current free trial](https://www.twilio.com/docs/usage/trials) allows messages only to verified recipients and only with predefined message templates. The custom rain alert text in this script therefore cannot be sent on the free trial. A preset trial SMS was delivered separately through Twilio's Console; it does not validate the custom script. Scheduled workflows run from GitHub's default branch; inactive public repositories may have their schedule disabled after 60 days according to [GitHub's workflow guidance](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows).
