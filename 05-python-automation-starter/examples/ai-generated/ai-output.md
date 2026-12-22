**A. New tests**

```python
@pytest.mark.case("TC-010")
def test_successful_login_resets_failure_count(demo, login_page):
    demo.add_user("lock04@example.com", GOOD)
    for _ in range(4):
        login_page.submit("lock04@example.com", WRONG)
        expect(login_page.message(WRONG_LOGIN)).to_be_visible()
        expect(login_page.message(LOCKED)).to_be_hidden()
    login_page.submit("lock04@example.com", GOOD)
    expect(login_page.dashboard_title).to_be_visible()

    # Log out in the same context, so cookies and storage are not cleared by the test
    login_page.logout_button.click()
    expect(login_page.login_button).to_be_visible()

    for _ in range(4):
        login_page.submit("lock04@example.com", WRONG)
        expect(login_page.message(WRONG_LOGIN)).to_be_visible()
        expect(login_page.message(LOCKED)).to_be_hidden()
    login_page.submit("lock04@example.com", GOOD)
    expect(login_page.dashboard_title).to_be_visible()


@pytest.mark.case("TC-022")
def test_badly_formatted_email_does_not_open_dashboard(login_page):
    login_page.submit("user05.example.com", GOOD)
    expect(login_page.dashboard_title).to_be_hidden()  # the message is still TBD (Q7)


@pytest.mark.case("TC-027")
def test_wrong_password_while_locked_does_not_open_dashboard(demo, login_page):
    demo.add_user("lock10@example.com", GOOD)
    login_page.submit_times(5, "lock10@example.com", WRONG)
    expect(login_page.message(LOCKED)).to_be_visible()

    login_page.submit("lock10@example.com", WRONG)
    expect(login_page.dashboard_title).to_be_hidden()  # the message is still TBD (Q1)
```

**B. Not automated**

| ID | Reason | What is needed |
|---|---|---|
| TC-013 | The whole expected result is TBD (Q2). The case also needs a frozen clock, and the code shown only uses `demo.advance_clock`, while the real clock keeps running. | An answer to Q2 (is the account locked or unlocked at exactly 15:00?), and a way to freeze the server clock and set it to an exact second. |

I haven't run these tests. TC-022 assumes the form sends a badly formatted email to the server. If browser validation blocks it, `login_page.submit` will time out waiting for navigation.
