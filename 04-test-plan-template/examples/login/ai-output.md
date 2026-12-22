```markdown
# Test plan: Login with email and password ("Đăng nhập")

**Owner:** MISSING | **Release date:** Friday this week (time MISSING) | **Last updated:** MISSING

## Goal

Decide whether login is safe to release on Friday and to show at the client demo: customers can get in and see their orders, and the lockout works.

## Scope

| In scope | Out of scope | Why it is out |
|---|---|---|
| AC1–AC5 | Forgot password | Planned for next sprint. **Risk:** a customer who forgets their password has no self-service way back in. |
| Chrome (platform to confirm, Q2) and Safari on iPhone | Android devices | Deferred by the team. **Risk:** Android customers get an untested login. |
| Access to order pages without login; seeing only your own orders (proposed) | Load testing, full penetration test (proposed) | No requirement given, and no time set aside. This plan does not show the login is secure against attack. |

## Main risks

| Risk | Likelihood | Impact | How we test it |
|---|---|---|---|
| R1. Lockout is wrong: no lock after 5 failures (password guessing), locks too early, or never unlocks (customer shut out) | High | High | Attempts 4, 5 and 6; correct password during lock; login after 15 minutes; whether a success resets the count; same account from a second browser |
| R2. A valid customer cannot log in or does not reach "Tổng quan", including during the demo | Medium | High | AC1 on both browsers; iPhone autofill and auto-capitalized email; spaces around email; double tap on "Đăng nhập"; smoke test on the demo environment |
| R3. Order data is exposed: pages open without login, or a customer sees another's orders (proposed) | Low | High | Open the URL of "Tổng quan" and of an order while logged out; log in as two customers and try each other's order URLs |
| R4. A valid 8- or 32-character password is rejected or cut off | Medium | Medium | Lengths 7, 8, 32, 33 wherever the limit applies (Q4) |
| R5. Messages reveal which emails have accounts | Medium | Medium | Compare registered and unregistered emails, for both wrong password and repeated failures |
| R6. Locked or forgetful customers are stuck; anyone who knows an email may be able to lock that account (proposed) | Medium | Medium | Testing cannot remove this. Confirm the lock rule and who can help a customer (Q3, Q7) |
| R7. Empty fields show the wrong or no message | Low | Low | Empty email, empty password, both empty; exact text of "Vui lòng nhập email" and "Vui lòng nhập mật khẩu" |

## Approach

- **Manual first:** AC1–AC5 and R1–R5, with "Email hoặc mật khẩu không đúng" and "Tài khoản tạm khóa, vui lòng thử lại sau 15 phút" checked word for word.
- **Lockout (proposed):** wait the real 15 minutes at least once per browser, using spare accounts and testing other things meanwhile. Changing the server clock is not needed for this and could disturb others on staging.
- **Playwright, only if time allows (proposed):** AC1–AC3. Automate AC4 only if dev can shorten the lock duration or reset locks. Playwright's WebKit does not replace a check on a real iPhone.
- **Capacity:** about 4 person-days before Friday (Tuesday afternoon: 1; Wednesday: 1, Lan only; Thursday: 2), assuming both work full time on this.
- **Fit (proposed, rough):** manual testing of the above about 2 person-days, fixes retest and regression about 1, Playwright about 1. This leaves no slack, so "test everything" does not fit.
- **Cut in this order (proposed):** 1) Playwright, 2) R7 variations on the second browser, 3) R5. Keep R1–R3.

## Environment and data

- **Where:** staging. Demo environment: MISSING.
- **Devices:** iPhone with Safari (model and iOS version MISSING); Chrome (platform and version MISSING).
- **Accounts and data (proposed):** two customers with different orders; several spare accounts for lockout; passwords of 8 and 32 characters; one unregistered email.
- **Provided by:** MISSING.
- **Needed from dev:** a way to unlock accounts on staging.

## Schedule

| Activity | Who | When |
|---|---|---|
| Answer Q1–Q5, prepare accounts (proposed) | Lan, Minh, PO, dev | Before the build arrives |
| Deliver build to staging | Dev | Tuesday afternoon |
| Smoke test, AC1–AC3 (proposed) | Lan, Minh | Tuesday afternoon |
| Lockout and password length (proposed) | Lan | Wednesday (Minh off) |
| Order access, iPhone, retest (proposed) | Lan, Minh | Thursday |
| Playwright, if time (proposed) | Minh | Thursday |
| Go / no-go (proposed) | PO, Lan, Minh | Thursday, end of day |
| Smoke test on demo environment (proposed) | MISSING | Before the demo |

## Ready to release when

All proposed:

- Do AC1–AC4 pass on Chrome and on Safari on iPhone?
- Is AC5 confirmed and passing where it applies?
- Are order pages blocked when logged out, and does each customer see only their own orders?
- Are all defects that block login, break lockout or expose data fixed and retested?
- Has the PO accepted in writing that Android is untested and there is no forgot password?
- Has the smoke test passed on the release build?

## Open questions

| ID | Question | Who answers | Needed by |
|---|---|---|---|
| Q1 | "khach demo sang thu 6": is the client demo on Friday **morning**, or has it been **moved to** Friday? What time is the release, and which environment does the demo use? | PO | Tuesday |
| Q2 | "test chrome voi safari iphone": Chrome on desktop, on iPhone, or both? | PO | Tuesday |
| Q3 | Lockout: counted per account, device or IP? Does a success reset it? Do attempts during the lock extend it? What does an unregistered email show? | PO, dev | Tuesday |
| Q4 | AC5: does 8–32 apply on the login screen or only when a password is set? If on login, what message shows, and does it count as a failed attempt? | PO | Tuesday |
| Q5 | Can dev unlock accounts and shorten the lock duration on staging? | Dev | Tuesday |
| Q6 | With both fields empty, should both messages show? Are spaces and capitals in email ignored? | PO | Wednesday |
| Q7 | Who helps a locked or forgetful customer until forgot password ships? | PO | Thursday |
| Q8 | The story says customers log in to see orders, AC1 says they land on "Tổng quan". Are orders shown there, and is that page in this release? | PO | Tuesday |
```

## Decide first

1. **"Test everything" (PO) vs. about 4 person-days with Minh off Wednesday.** I recommend agreeing on R1–R3 and AC1–AC5 as the must-do work, with Playwright optional and Android deferred.
2. **Release and demo both on Friday.** I recommend go/no-go on Thursday evening, releasing then if you can, and no new build on Friday before the demo. This also needs the answer to Q1.
3. **Lockout rule (AC4).** It is too loosely defined to pass or fail. I recommend the PO and dev settle Q3 before the build arrives.
4. **How to test the 15-minute lock.** I recommend not changing the server time. Wait it out manually, and ask dev for an unlock method and, for automation, a configurable duration.
5. **No forgot password at release.** I recommend the PO names a manual way to help locked-out customers and accepts the gap explicitly.
