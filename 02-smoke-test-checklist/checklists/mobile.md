# Mobile smoke checklist

Build: ______  Environment: ______  Tester: ______  Date: ______

| | ID | Area | Check | Pass when | Blocker |
|---|---|---|---|---|---|
| ☐ | MOB-01 | Install | Install the release build on a clean device | Installation succeeds and the version number is correct | Yes |
| ☐ | MOB-02 | Install | Update from the previous store version | The app opens and existing data and login behave as designed | Yes |
| ☐ | MOB-03 | Launch | Open the app from a cold start | The first screen appears without a crash or freeze | Yes |
| ☐ | MOB-04 | Login | Log in with a valid test account | The user reaches the expected screen | Yes |
| ☐ | MOB-05 | Login | Close the app fully and open it again | The session is kept or ended as designed | No |
| ☐ | MOB-06 | Navigation | Open each main tab or menu item | Every screen opens without a crash | Yes |
| ☐ | MOB-07 | Core flow | Complete the most important user journey end to end | The journey finishes and the result is saved on the server | Yes |
| ☐ | MOB-08 | Permissions | Deny one permission the app asks for | The app explains the limit and does not crash | No |
| ☐ | MOB-09 | Interruption | Send the app to the background during the core flow then return | The app continues without losing entered data | No |
| ☐ | MOB-10 | Network | Turn on airplane mode and use the core flow | An offline message is shown and the app recovers when the network returns | No |
| ☐ | MOB-11 | Push | Send a test push notification and tap it | It arrives and opens the right screen | No |
| ☐ | MOB-12 | Device | Repeat MOB-03 and MOB-07 on the oldest supported OS version | Both work | Yes |
| ☐ | MOB-13 | Change | Try the main change in this release once | It works as described in the release notes | Yes |

**Decision:** Go / No-go  **Bugs:** ______
