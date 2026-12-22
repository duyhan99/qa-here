**Check before running:** the release note says the empty-email message changed, but TC-004 still expects "Vui lòng nhập email". Confirm the new wording first, or TC-004 may fail on a correct build.

I read the release changes as: account locking after wrong passwords was fixed, the empty-email message was changed, and a "Quên mật khẩu" button was added.

## A. Smoke set

| Order | ID | Title | Why it is in | If it fails: Stop or Continue |
|---|---|---|---|---|
| 1 | TC-001 | Log in with correct email and password | Main success path; the build is unusable without it | **Stop** |
| 2 | TC-002 | Reject wrong password for a registered email | Guards against access without permission | **Stop** if "Tổng quan" opens; **Continue** if only the message is wrong |
| 3 | TC-004 | Empty email | Main path of the changed message; check against the confirmed new wording | **Continue**; **Stop** if "Tổng quan" opens |
| 4 | TC-007 | 4 wrong passwords do not lock the account | The lock fix must not lock users out too early | **Stop** if the account locks or the correct password is rejected; **Continue** if only a message is wrong |
| 5 | TC-008 | 5th wrong password locks the account | Main path of the lock fix, including the exact lock message | **Stop** if no lock occurs; **Continue** if only the message text is wrong |
| 6 | TC-009 | Locked account rejects the correct password in another browser | Shows the lock is actually enforced, not just displayed in one browser. The message shown is TBD (Q1), but pass/fail is clear: "Tổng quan" must not open | **Stop** |

Start each case signed out, on the login page. Each case uses its own account. The lock cases need accounts with no failed attempts, so reset them before any rerun.

## B. Close calls left out

- **TC-010** (success resets the failure count): the most relevant omission, since the lock logic changed. It is a longer secondary rule; add it first if the fix touched failure counting.
- **TC-011** (locking one account does not lock another): worth adding if the fix changed how locks are stored or keyed.
- **TC-014** (unlocked at 15:01): needs a long wait or a clock change.
- **TC-005** (empty password): the release note mentions only the email message.
- **TC-025** (SQL injection string): TC-002 and TC-009 already cover the two access failures chosen for smoke.

## C. Gaps

- **"Quên mật khẩu" button:** this release change has no test case. Nothing checks that the button appears, can be clicked, or leads to the right place. Check it before release.
- **Access without signing in:** no case opens "Tổng quan" directly while signed out.
- **Sign out:** no case verifies it. TC-010 only uses it as a step.
- **Lock expiry:** cases exist, but none is in this set because of the timing requirement. If the fix touched lock duration, run TC-014 separately.
- **New empty-email message:** TC-004 has the old text unless the wording happens to match. The expected result needs confirming.

## D. Run order

```
TC-001 TC-002 TC-004 TC-007 TC-008 TC-009
```
