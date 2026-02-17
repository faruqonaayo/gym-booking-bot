from selenium import webdriver
import os

from selenium.common import TimeoutException
from selenium.webdriver.support.expected_conditions import *
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.by import By

ACCOUNT_EMAIL = "faruq@test.com"  # The email you registered with
ACCOUNT_PASSWORD = "Dev12345"      # The password you used during registration
GYM_URL = "https://appbrewery.github.io/gym/"

# keeping chrome opened after automation task
chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach", True)

# storing chrome profile to a directory
user_data_dir = os.path.join(os.getcwd(), "chrome_profile")
chrome_options.add_argument(f"--user-data-dir={user_data_dir}")

driver = webdriver.Chrome(options=chrome_options)

# going to the gym website
driver.get(GYM_URL)

# creating an explicit wait that helps to pause the program execution while checking if a condition is met
wait = WebDriverWait(driver, 2)


def login():
    """
    This function logs user into the application
    :return:
    """
    login_button = wait.until(element_to_be_clickable((By.ID, "login-button")))
    login_button.click()

    email_field = wait.until(presence_of_element_located((By.NAME, "email")))
    email_field.clear()
    email_field.send_keys(ACCOUNT_EMAIL)

    password_field = wait.until(presence_of_element_located((By.NAME, "password")))
    password_field.clear()
    password_field.send_keys(ACCOUNT_PASSWORD)

    submit_button = wait.until(element_to_be_clickable((By.ID, "submit-button")))
    submit_button.click()

    schedule_page = wait.until(presence_of_element_located((By.ID, "schedule-page")))

    if schedule_page is not None:
        print("Successfully logged in ✔️!")
    else:
        print("Login failed. Please check your credentials ❌")

booked_classes = 0
waitlisted_classes = 0
already_booked_or_waitlisted = 0

def make_booking(day,time):
    """
    This function helps users to make a booking for a particular day and time
    :param day: str
    :param time: str example 6:00PM
    :return:
    """
    global booked_classes
    global waitlisted_classes
    global already_booked_or_waitlisted

    all_days_group = wait.until(presence_of_all_elements_located((By.CSS_SELECTOR, "div[id^='day-group']")))
    selected_day_group = [day_group for day_group in all_days_group if day.lower() in day_group.get_attribute("id")]

    if len(selected_day_group) != 1:
        print("The selected day is not in the booking")
        return
    else:
        selected_day_group = selected_day_group[0]

    all_classes = selected_day_group.find_elements(By.CSS_SELECTOR, "div[id^='class-card-']")

    time_class = [gym_class for gym_class in all_classes if time in gym_class.text]

    if len(time_class) != 1:
        print("The selected time is not in the booking")
        return
    else:
        time_class = time_class[0]

    action_button = time_class.find_element(By.TAG_NAME, "button")

    class_title_tag = time_class.find_element(By.TAG_NAME, "h3")
    class_title = class_title_tag.text
    class_date_tag = selected_day_group.find_element(By.TAG_NAME, "h2")
    class_date = class_date_tag.text.split(", ")[1].replace(")", "")

    if action_button.text == "Book Class":
        action_button.click()
        booked_classes+=1
        print(f"✓ Booked: {class_title} on {day}, {class_date}")
    elif action_button.text == "Join Waitlist":
        action_button.click()
        waitlisted_classes+=1
        print(f"✓ Waitlisted: {class_title} on {day}, {class_date}")
    elif action_button.text == "Booked":
        already_booked_or_waitlisted+=1
        print(f"✓ Already Booked: {class_title} on {day}, {class_date}")
    else:
        already_booked_or_waitlisted+=1
        print(f"✓ Already Waitlisted: {class_title} on {day}, {class_date}")


def print_summary():
    """This function prints the summary of the booking"""
    global booked_classes
    global waitlisted_classes
    global already_booked_or_waitlisted

    print(f"\n--- Booking Summary ---\n"
          f"Classes booked: {booked_classes}\n"
          f"Waitlisted: {waitlisted_classes}\n"
          f"Already booked or waitlisted: {already_booked_or_waitlisted}\n"
          f"Total class processed: {already_booked_or_waitlisted + waitlisted_classes + booked_classes}\n\n")

def verify_class_bookings():
    """This function verifies the class bookings are correct"""
    global already_booked_or_waitlisted

    my_bookings_link = driver.find_element(By.ID, "my-bookings-link")
    my_bookings_link.click()

    wait.until(presence_of_element_located((By.ID, "my-bookings-page")))

    booking_cards = driver.find_elements(By.CLASS_NAME, "MyBookings_bookingCard__VRdrR")
    number_of_booking_cards = len(booking_cards)

    total_class_processed = already_booked_or_waitlisted + waitlisted_classes + booked_classes

    if number_of_booking_cards == total_class_processed:
        print("--- VERIFICATION RESULT ---\n"
              f"Expected: {total_class_processed} bookings\n"
              f"Found: {number_of_booking_cards} bookings\n"
              f"✅ SUCCESS: All bookings verified!\n")
    else:
        print("--- VERIFICATION RESULT ---\n"
              f"Expected: {total_class_processed} bookings\n"
              f"Found: {number_of_booking_cards} bookings\n"
              f"❌ Failed: All bookings not verified!\n")


def retry(func, retries=7, description=None):
    """This function retry a function to give our program resilience"""
    number_of_attempts = (7 - retries) + 1
    print(f"{description}, Number of Attempts: {number_of_attempts}")

    try:
        return func()
    except TimeoutException:
        retry(func, retries=retries-1, description=description)


retry(login, retries=7, description="Login to Gym App")
make_booking("Tue", "6:00 PM")
make_booking("Thu", "6:00 PM")
print_summary()
retry(verify_class_bookings, retries=7, description="Verify class bookings")

driver.quit()