# API smoke checklist

Build: ______  Environment: ______  Tester: ______  Date: ______

| | ID | Area | Check | Pass when | Blocker |
|---|---|---|---|---|---|
| ☐ | API-01 | Deploy | Call the health or version endpoint | It reports healthy and the version being released | Yes |
| ☐ | API-02 | Auth | Get a token with a valid test account | A usable token is returned | Yes |
| ☐ | API-03 | Auth | Call a protected endpoint without a token | Access is refused with the documented status code | Yes |
| ☐ | API-04 | Access | Read another test user's resource | Access is refused and no data is returned | Yes |
| ☐ | API-05 | Core flow | Create one main resource with valid data | The documented status code and fields are returned | Yes |
| ☐ | API-06 | Core flow | Read the resource created in API-05 | The returned values match what was sent | Yes |
| ☐ | API-07 | Core flow | Update then delete that resource where supported | Each change is visible on the next read | Yes |
| ☐ | API-08 | Validation | Send one request with a required field missing | The documented validation error is returned and nothing is saved | No |
| ☐ | API-09 | Lists | Read the main list endpoint with paging | Page size and order match the documentation | No |
| ☐ | API-10 | Contract | Compare one main response with the API documentation | No field that clients rely on is missing or changed type | Yes |
| ☐ | API-11 | Integration | Trigger one key integration in sandbox mode | The external system receives it and the status is updated | Yes |
| ☐ | API-12 | Speed | Note the response time of the core endpoints | No obvious slowdown compared with the previous release | No |
| ☐ | API-13 | Change | Call the endpoint changed in this release once | It behaves as described in the release notes | Yes |

**Decision:** Go / No-go  **Bugs:** ______
