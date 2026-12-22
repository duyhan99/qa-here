# Web smoke checklist

Build: ______  Environment: ______  Tester: ______  Date: ______

| | ID | Area | Check | Pass when | Blocker |
|---|---|---|---|---|---|
| ☐ | WEB-01 | Deploy | Open the site on the target environment | The version or build shown is the one being released | Yes |
| ☐ | WEB-02 | Load | Open the home page in a private window | The page loads over HTTPS with content and styling and no error page | Yes |
| ☐ | WEB-03 | Load | Open the browser console on the home page | No new red errors compared with the previous release | No |
| ☐ | WEB-04 | Login | Log in with a valid test account | The user reaches the expected page | Yes |
| ☐ | WEB-05 | Login | Log in with a wrong password | Access is refused and an error message is shown | Yes |
| ☐ | WEB-06 | Login | Log out then press the browser Back button | Private data is not usable and a new login is required | Yes |
| ☐ | WEB-07 | Navigation | Open each main menu item | Every page opens without an error | Yes |
| ☐ | WEB-08 | Core flow | Complete the most important user journey end to end | The journey finishes and the result is saved | Yes |
| ☐ | WEB-09 | Core flow | Reload the page after saving | The saved data is still there and correct | Yes |
| ☐ | WEB-10 | Core flow | Search or filter the main list | Results match the search term | No |
| ☐ | WEB-11 | Forms | Submit one important form with a required field empty | A clear message is shown and nothing is saved | No |
| ☐ | WEB-12 | Access | Open an admin or private URL as a normal user | Access is refused | Yes |
| ☐ | WEB-13 | Integration | Trigger one key integration such as email or payment in sandbox mode | The external system receives it and the app shows the right status | Yes |
| ☐ | WEB-14 | Browser | Repeat WEB-04 and WEB-08 at phone width or on a second browser | Both work and nothing blocks the main buttons | No |
| ☐ | WEB-15 | Change | Try the main change in this release once | It works as described in the release notes | Yes |

**Decision:** Go / No-go  **Bugs:** ______
