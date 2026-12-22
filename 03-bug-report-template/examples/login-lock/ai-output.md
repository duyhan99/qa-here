```markdown
# [Login] No lockout after 5 wrong passwords; correct password on 6th attempt still logs in

| Field | Value |
|---|---|
| Severity | High: the account lockout security rule (AC4) fails |
| Priority | Set in triage |
| Environment | Staging; URL: MISSING; version/build: MISSING |
| Device | Windows (version MISSING); Chrome (version MISSING) |
| Reproducibility | MISSING out of MISSING. One run is described in detail; a 1-tab retry may also have failed (not confirmed, see Notes) |
| Requirement or test case | AC4 |

## Preconditions
- Account `lock02@example.com` exists on staging.
- The correct password for this account: MISSING (get it from the reporter or reset it; do not paste it into this report).
- The account is not locked and has no earlier failed attempts (MISSING: not confirmed for the reported run).

## Steps to reproduce
1. Open the login page on staging in Chrome (URL: MISSING).
2. Enter `lock02@example.com` as the email.
3. Enter the wrong password `Wrong@123456`.
4. Click "Đăng nhập".
5. Repeat steps 3–4 four more times, for 5 consecutive wrong attempts in total.
6. Enter the correct password for the account.
7. Click "Đăng nhập" (6th attempt).

## Expected result
Per AC4, after 5 consecutive wrong passwords:
- The account is locked for 15 minutes.
- The message "Tài khoản tạm khóa, vui lòng thử lại sau 15 phút" is shown.
- The 6th attempt, even with the correct password, does not log the user in.

## Actual result
- Each of the 5 wrong attempts shows "Email hoặc mật khẩu không đúng".
- The account is not locked.
- The 6th attempt, with the correct password, goes straight to the "Tổng quan" page.

## Evidence
MISSING (no screenshot, recording, network log or timestamp provided).

## Notes
- Reporter's theory (unverified guess): having 2 tabs open made the system count the attempts incorrectly.
- The reporter retried with 1 tab and wrote "hinh nhu cung bi" ("it seemed to happen too"). This is not a confirmed reproduction.
- It is not stated exactly how the 2 tabs were used during the earlier testing.
- Deadline: there is a customer demo the day after the notes were written ("mai"; date MISSING). The reporter asks for Critical. Severity is kept at High because the notes show no data loss, actual breach or core function being down. Please take the demo into account when setting priority.
- Reporter's phone number: [REDACTED].
```

**Before you submit**

1. **Rerun in a single tab.** Use an unlocked account with no earlier failed attempts, such as after a counter reset. Do the steps above 2–3 times and record how many runs fail. If it fails with one tab, two tabs are not needed to trigger the bug.
2. **Keep entering the wrong password, up to about 10 times.** Does "Tài khoản tạm khóa, vui lòng thử lại sau 15 phút" ever appear, and on which attempt? This separates "locks too late" from "never locks". Do this as a separate run from item 1.
3. **What is the staging URL and build/version?**
4. **Capture evidence:** a screen recording of all 6 attempts, the time of the test (with time zone), and the login request's status and response from Chrome DevTools → Network.
5. **If you used 2 tabs, how?** For example, did you alternate attempts between them, and was either tab already logged in?
6. **What are your Chrome and Windows versions?**
7. **Ask the developer or PO whether lockout is enabled on staging with the AC4 values** (5 attempts, 15 minutes).

I replaced your phone number with [REDACTED]. I kept `lock02@example.com` and the wrong password, since the developer needs them to reproduce the bug.
