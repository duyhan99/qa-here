import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage

GOOD = "Test@123456"
WRONG = "Wrong@123456"
WRONG_LOGIN = "Email hoặc mật khẩu không đúng"
LOCKED = "Tài khoản tạm khóa, vui lòng thử lại sau 15 phút"


@pytest.mark.smoke
@pytest.mark.case("TC-001")
def test_correct_login_opens_dashboard(demo, login_page):
    demo.add_user("user01@example.com", GOOD)
    login_page.submit("user01@example.com", GOOD)
    expect(login_page.dashboard_title).to_be_visible()


@pytest.mark.parametrize("email, password", [
    pytest.param("user02@example.com", WRONG, id="wrong-password",
                 marks=[pytest.mark.case("TC-002"), pytest.mark.smoke]),
    pytest.param("nobody@example.com", GOOD, id="unregistered-email", marks=pytest.mark.case("TC-003")),
    pytest.param("user02@example.com", "' OR '1'='1", id="sql-injection", marks=pytest.mark.case("TC-025")),
])
def test_wrong_login_is_refused(demo, login_page, email, password):
    demo.add_user("user02@example.com", GOOD)
    login_page.submit(email, password)
    expect(login_page.message(WRONG_LOGIN)).to_be_visible()
    expect(login_page.dashboard_title).to_be_hidden()


@pytest.mark.parametrize("email, password, message", [
    pytest.param("", GOOD, "Vui lòng nhập email", id="email",
                 marks=[pytest.mark.case("TC-004"), pytest.mark.smoke]),
    pytest.param("user03@example.com", "", "Vui lòng nhập mật khẩu", id="password",
                 marks=pytest.mark.case("TC-005")),
])
def test_empty_field_shows_message(login_page, email, password, message):
    login_page.submit(email, password)
    expect(login_page.message(message)).to_be_visible()
    expect(login_page.dashboard_title).to_be_hidden()


@pytest.mark.smoke
@pytest.mark.case("TC-007")
def test_four_wrong_passwords_do_not_lock(demo, login_page):
    demo.add_user("lock01@example.com", GOOD)
    for _ in range(4):
        login_page.submit("lock01@example.com", WRONG)
        expect(login_page.message(WRONG_LOGIN)).to_be_visible()
    login_page.submit("lock01@example.com", GOOD)
    expect(login_page.dashboard_title).to_be_visible()


@pytest.mark.smoke
@pytest.mark.case("TC-008")
def test_fifth_wrong_password_locks(demo, login_page):
    demo.add_user("lock02@example.com", GOOD)
    login_page.submit_times(5, "lock02@example.com", WRONG)
    expect(login_page.message(LOCKED)).to_be_visible()


@pytest.mark.smoke
@pytest.mark.case("TC-009")
def test_lock_applies_in_another_browser(demo, login_page, new_context):
    demo.add_user("lock03@example.com", GOOD)
    login_page.submit_times(5, "lock03@example.com", WRONG)
    expect(login_page.message(LOCKED)).to_be_visible()

    # A new context has its own cookies, like a second browser
    other = LoginPage(new_context().new_page())
    other.open()
    other.submit("lock03@example.com", GOOD)
    expect(other.login_button).to_be_visible()
    expect(other.dashboard_title).to_be_hidden()  # the message is still TBD (Q1)


@pytest.mark.case("TC-011")
def test_locking_one_account_does_not_lock_another(demo, login_page):
    demo.add_user("lock05@example.com", GOOD)
    demo.add_user("user04@example.com", GOOD)
    login_page.submit_times(5, "lock05@example.com", WRONG)
    expect(login_page.message(LOCKED)).to_be_visible()
    login_page.submit("user04@example.com", GOOD)
    expect(login_page.dashboard_title).to_be_visible()


@pytest.mark.case("TC-012", "TC-014")
def test_lock_ends_after_15_minutes(demo, login_page):
    demo.add_user("lock06@example.com", GOOD)
    login_page.submit_times(4, "lock06@example.com", WRONG)
    demo.freeze_clock()
    login_page.submit("lock06@example.com", WRONG)
    expect(login_page.message(LOCKED)).to_be_visible()

    demo.advance_clock(14 * 60 + 59)
    login_page.submit("lock06@example.com", GOOD)
    expect(login_page.login_button).to_be_visible()
    expect(login_page.dashboard_title).to_be_hidden()

    demo.advance_clock(2)  # 15:01 after the lock
    login_page.submit("lock06@example.com", GOOD)
    expect(login_page.dashboard_title).to_be_visible()


@pytest.mark.parametrize("password", [
    pytest.param("Aa1@bcde", id="8", marks=pytest.mark.case("TC-017")),
    pytest.param("Aa1@bcdef", id="9", marks=pytest.mark.case("TC-018")),
    pytest.param("Abcd@12345Abcd@12345Abcd@12345A", id="31", marks=pytest.mark.case("TC-019")),
    pytest.param("Abcd@12345Abcd@12345Abcd@12345Ab", id="32", marks=pytest.mark.case("TC-020")),
])
def test_password_length_limits(demo, login_page, password):
    demo.add_user("len@example.com", password)
    login_page.submit("len@example.com", password)
    expect(login_page.dashboard_title).to_be_visible()
