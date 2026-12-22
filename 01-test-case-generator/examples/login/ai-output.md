## A. Acceptance criteria

| ID | Restatement |
|---|---|
| AC1 | Entering the correct email and password and clicking "Đăng nhập" opens the "Tổng quan" page. |
| AC2 | A wrong email or password shows "Email hoặc mật khẩu không đúng". |
| AC3 | An empty email shows "Vui lòng nhập email", and an empty password shows "Vui lòng nhập mật khẩu". |
| AC4 | 5 consecutive wrong passwords lock the account for 15 minutes and show "Tài khoản tạm khóa, vui lòng thử lại sau 15 phút". |
| AC5 | The password is 8 to 32 characters long. |

## B. Open questions

- **Q1 (AC4):** While the account is locked, what is shown when the user submits a correct or a wrong password? Do attempts during the lock extend or restart the 15 minutes?
- **Q2 (AC4):** When do the "15 phút" start, and is the account locked or unlocked at exactly 15:00?
- **Q3 (AC4):** After the lock expires, does the failed-attempt counter restart from 0?
- **Q4 (AC4):** What counts towards "Nhập sai mật khẩu 5 lần liên tiếp"?
  - Does the count expire after some time, or reset when the browser is closed?
  - Are attempts from different devices added together?
  - Do empty or wrong-length passwords count?
  - What happens after 5 attempts with an unregistered email?
- **Q5 (AC5):** Is "Mật khẩu từ 8 đến 32 ký tự" checked on the login form, or only when a password is set? What should login show for 7 or 33 characters?
- **Q6 (AC1, AC2):** Is the email case-insensitive, and are leading or trailing spaces trimmed?
- **Q7 (AC2):** For a badly formatted email, should the form show "Email hoặc mật khẩu không đúng" or a format validation message?
- **Q8 (AC1, AC2):** Is the password case-sensitive?

## C. Test cases

Before running:
- Create the accounts listed in the preconditions. They are kept separate so that failed attempts in one case do not lock another.
- Reset the accounts before any rerun.
- TC-012 to TC-015 are easiest with a test environment where the server clock can be advanced. Without one, wait in real time.

```csv
id,title,type,priority,technique,preconditions,steps,test_data,expected_result,requirement_ref,automation
"TC-001","Log in with correct email and password","Positive","High","EP","Account user01@example.com exists with password Test@123456; login page is open","1. Enter the email | 2. Enter the password | 3. Click ""Đăng nhập""","Email: user01@example.com; Password: Test@123456","The ""Tổng quan"" page opens","AC1","Yes"
"TC-002","Reject wrong password for a registered email","Negative","High","EP","Account user02@example.com exists with password Test@123456 and no failed attempts; login page is open","1. Enter the email | 2. Enter the wrong password | 3. Click ""Đăng nhập""","Email: user02@example.com; Password: Wrong@123456","""Email hoặc mật khẩu không đúng"" is displayed; ""Tổng quan"" does not open","AC2","Yes"
"TC-003","Reject unregistered email","Negative","High","EP","No account exists for nobody@example.com; login page is open","1. Enter the email | 2. Enter the password | 3. Click ""Đăng nhập""","Email: nobody@example.com; Password: Test@123456","""Email hoặc mật khẩu không đúng"" is displayed; ""Tổng quan"" does not open","AC2","Yes"
"TC-004","Empty email","Negative","High","Decision Table","Login page is open","1. Leave the email field empty | 2. Enter the password | 3. Click ""Đăng nhập""","Email: empty; Password: Test@123456","""Vui lòng nhập email"" is displayed; ""Tổng quan"" does not open","AC3","Yes"
"TC-005","Empty password","Negative","High","Decision Table","Account user03@example.com exists with password Test@123456; login page is open","1. Enter the email | 2. Leave the password field empty | 3. Click ""Đăng nhập""","Email: user03@example.com; Password: empty","""Vui lòng nhập mật khẩu"" is displayed; ""Tổng quan"" does not open","AC3","Yes"
"TC-006","Both fields empty","Negative","Medium","Decision Table","Login page is open","1. Leave both fields empty | 2. Click ""Đăng nhập""","Email: empty; Password: empty","Both ""Vui lòng nhập email"" and ""Vui lòng nhập mật khẩu"" are displayed; ""Tổng quan"" does not open","AC3","Yes"
"TC-007","4 wrong passwords do not lock the account","Boundary","High","BVA","Account lock01@example.com exists with password Test@123456 and no failed attempts; login page is open","1. Enter the email and wrong password, then click ""Đăng nhập"" 4 times in a row | 2. Enter the correct password | 3. Click ""Đăng nhập""","Email: lock01@example.com; Wrong: Wrong@123456; Correct: Test@123456","Each of the 4 wrong attempts shows ""Email hoặc mật khẩu không đúng""; the correct attempt opens ""Tổng quan""","AC4; AC1; AC2","Yes"
"TC-008","5th wrong password locks the account","Boundary","High","BVA","Account lock02@example.com exists with password Test@123456 and no failed attempts; login page is open","1. Enter the email and wrong password, then click ""Đăng nhập"" 4 times in a row | 2. Submit the same wrong password a 5th time","Email: lock02@example.com; Wrong: Wrong@123456","On the 5th attempt ""Tài khoản tạm khóa, vui lòng thử lại sau 15 phút"" is displayed","AC4","Yes"
"TC-009","Locked account rejects the correct password in another browser","Negative","High","State Transition","Account lock03@example.com exists with password Test@123456 and no failed attempts; two different browsers are available","1. In browser 1, submit the wrong password 5 times in a row | 2. Confirm the lock message appears | 3. In browser 2, enter the email and correct password | 4. Click ""Đăng nhập""","Email: lock03@example.com; Wrong: Wrong@123456; Correct: Test@123456","""Tổng quan"" does not open; message shown: TBD (Q1)","AC4","Yes"
"TC-010","Successful login resets the consecutive failure count","Positive","High","State Transition","Account lock04@example.com exists with password Test@123456 and no failed attempts; login page is open","1. Submit the wrong password 4 times | 2. Log in with the correct password | 3. Open the login page in a new private window | 4. Submit the wrong password 4 times | 5. Log in with the correct password","Email: lock04@example.com; Wrong: Wrong@123456; Correct: Test@123456","The lock message never appears; both correct logins open ""Tổng quan""","AC4; AC1","Yes"
"TC-011","Locking one account does not lock another","Negative","Medium","Error Guessing","Accounts lock05@example.com and user04@example.com exist with password Test@123456 and no failed attempts; login page is open","1. Submit the wrong password 5 times for lock05@example.com | 2. Confirm the lock message appears | 3. Enter user04@example.com and its correct password | 4. Click ""Đăng nhập""","Locked: lock05@example.com; Other: user04@example.com; Wrong: Wrong@123456; Correct: Test@123456","user04@example.com reaches ""Tổng quan""","AC4; AC1","Yes"
"TC-012","Account still locked at 14:59","Boundary","High","BVA","Account lock06@example.com exists with password Test@123456 and no failed attempts; server clock can be advanced, or wait in real time","1. Submit the wrong password 5 times | 2. Record time T when the lock message appears | 3. At T + 14:59, submit the correct password","Email: lock06@example.com; Wrong: Wrong@123456; Correct: Test@123456","""Tổng quan"" does not open; message shown: TBD (Q1)","AC4","Yes"
"TC-013","Account state at exactly 15:00","Boundary","Medium","BVA","Account lock07@example.com exists with password Test@123456 and no failed attempts; server clock can be set to the exact second","1. Submit the wrong password 5 times | 2. Record time T when the lock message appears | 3. At T + 15:00, submit the correct password","Email: lock07@example.com; Wrong: Wrong@123456; Correct: Test@123456","TBD (Q2)","AC4","Maybe"
"TC-014","Account unlocked at 15:01","Boundary","High","BVA","Account lock08@example.com exists with password Test@123456 and no failed attempts; server clock can be advanced, or wait in real time","1. Submit the wrong password 5 times | 2. Record time T when the lock message appears | 3. At T + 15:01, submit the correct password","Email: lock08@example.com; Wrong: Wrong@123456; Correct: Test@123456","The ""Tổng quan"" page opens","AC4; AC1","Yes"
"TC-015","One wrong password after the lock expires","Negative","Medium","State Transition","Account lock09@example.com exists with password Test@123456 and no failed attempts; server clock can be advanced, or wait in real time","1. Submit the wrong password 5 times | 2. Wait or advance the clock 15:01 | 3. Submit the wrong password once","Email: lock09@example.com; Wrong: Wrong@123456","TBD (Q3)","AC4","Yes"
"TC-016","Password of 7 characters at login","Boundary","Medium","BVA","Account len07@example.com exists with password Test@123456 and no failed attempts; login page is open","1. Enter the email | 2. Enter the 7-character password | 3. Click ""Đăng nhập""","Email: len07@example.com; Password (7 chars): Aa1@bcd","TBD (Q5)","AC5","Yes"
"TC-017","Log in with an 8-character password","Boundary","High","BVA","Account len08@example.com exists with the password in test_data; login page is open","1. Enter the email | 2. Enter the password | 3. Click ""Đăng nhập""","Email: len08@example.com; Password (8 chars): Aa1@bcde","The ""Tổng quan"" page opens","AC5; AC1","Yes"
"TC-018","Log in with a 9-character password","Boundary","Low","BVA","Account len09@example.com exists with the password in test_data; login page is open","1. Enter the email | 2. Enter the password | 3. Click ""Đăng nhập""","Email: len09@example.com; Password (9 chars): Aa1@bcdef","The ""Tổng quan"" page opens","AC5; AC1","Yes"
"TC-019","Log in with a 31-character password","Boundary","Low","BVA","Account len31@example.com exists with the password in test_data; login page is open","1. Enter the email | 2. Enter the password | 3. Click ""Đăng nhập""","Email: len31@example.com; Password (31 chars): Abcd@12345Abcd@12345Abcd@12345A","The ""Tổng quan"" page opens","AC5; AC1","Yes"
"TC-020","Log in with a 32-character password","Boundary","High","BVA","Account len32@example.com exists with the password in test_data; login page is open","1. Enter the email | 2. Enter the password | 3. Click ""Đăng nhập""","Email: len32@example.com; Password (32 chars): Abcd@12345Abcd@12345Abcd@12345Ab","The ""Tổng quan"" page opens","AC5; AC1","Yes"
"TC-021","Password of 33 characters at login","Boundary","Medium","BVA","Account len33@example.com exists with the 32-character password Abcd@12345Abcd@12345Abcd@12345Ab and no failed attempts; login page is open","1. Enter the email | 2. Type or paste the 33-character password | 3. Note how many characters the field accepts | 4. Click ""Đăng nhập""","Email: len33@example.com; Password (33 chars): Abcd@12345Abcd@12345Abcd@12345Abc","TBD (Q5)","AC5","Yes"
"TC-022","Badly formatted email","Negative","Medium","EP","Login page is open","1. Enter the email | 2. Enter the password | 3. Click ""Đăng nhập""","Email: user05.example.com; Password: Test@123456","""Tổng quan"" does not open; message shown: TBD (Q7)","AC2","Yes"
"TC-023","Registered email with different case and surrounding spaces","Negative","Medium","Error Guessing","Account user06@example.com exists with password Test@123456 and no failed attempts; login page is open","1. Enter the email exactly as in test_data, including spaces | 2. Enter the password | 3. Click ""Đăng nhập""","Email (1 space before and after): "" USER06@Example.com ""; do not type the quote marks; Password: Test@123456","TBD (Q6)","AC1; AC2","Yes"
"TC-024","Password with different letter case","Security","High","Error Guessing","Account user07@example.com exists with password Test@123456 and no failed attempts; login page is open","1. Enter the email | 2. Enter the password in test_data | 3. Click ""Đăng nhập""","Email: user07@example.com; Password: tEST@123456","TBD (Q8)","AC1; AC2","Yes"
"TC-025","SQL injection string in the password field","Security","High","Error Guessing","Account user08@example.com exists with password Test@123456 and no failed attempts; login page is open","1. Enter the email | 2. Enter the injection string as the password | 3. Click ""Đăng nhập""","Email: user08@example.com; Password (11 chars): ' OR '1'='1","""Email hoặc mật khẩu không đúng"" is displayed; ""Tổng quan"" does not open","AC2","Yes"
```

## D. Coverage

| AC | Test case IDs |
|---|---|
| AC1 | TC-001, TC-007, TC-010, TC-011, TC-014, TC-017, TC-018, TC-019, TC-020, TC-023, TC-024 |
| AC2 | TC-002, TC-003, TC-007, TC-022, TC-023, TC-024, TC-025 |
| AC3 | TC-004, TC-005, TC-006 |
| AC4 | TC-007, TC-008, TC-009, TC-010, TC-011, TC-012, TC-013, TC-014, TC-015 |
| AC5 | TC-016, TC-017, TC-018, TC-019, TC-020, TC-021 |
