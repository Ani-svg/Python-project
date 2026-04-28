import pandas as pd
import math
import time
import os

PARKING_FILE = "parking.csv"
HISTORY_FILE = "parking_history.csv"
RATE = 20  # rs per hour

# slot names like P1S1, P1S2 etc (3 rows, 3 cols)
SLOTS = []
for r in range(1, 4):
    for c in range(1, 4):
        SLOTS.append(f"P{r}S{c}")


# represents one car that is currently parked
class Car:
    def __init__(self, number, slot, entry_time):
        self.number = number
        self.slot = slot
        self.entry_time = entry_time

    def show(self):
        print(f"  {self.number} | slot: {self.slot} | entered: {self.entry_time}")


# stores one completed parking session (after car leaves)
class ParkingRecord:
    def __init__(self, car_number, slot, entry_time, exit_time, hours, fee):
        self.car_number = car_number
        self.slot = slot
        self.entry_time = entry_time
        self.exit_time = exit_time
        self.hours = hours
        self.fee = fee

    def show_bill(self):
        print("\n--- Bill ---")
        print(f"Car:   {self.car_number}")
        print(f"Slot:  {self.slot}")
        print(f"Time:  {self.hours} hr(s)")
        print(f"Fee:   Rs.{self.fee}")
        print("------------")


def load_parked():
    if os.path.exists(PARKING_FILE):
        df = pd.read_csv(PARKING_FILE)
        cars = []
        for _, row in df.iterrows():
            c = Car(row["car"], row["slot"], row["entry_time"])
            cars.append(c)
        return cars
    return []


def load_history():
    if os.path.exists(HISTORY_FILE):
        return pd.read_csv(HISTORY_FILE)
    return pd.DataFrame(columns=["car", "slot", "entry_time", "exit_time", "hours", "fee"])


def save_parked(cars):
    rows = []
    for c in cars:
        rows.append({"car": c.number, "slot": c.slot, "entry_time": c.entry_time})
    df = pd.DataFrame(rows) if rows else pd.DataFrame(columns=["car", "slot", "entry_time"])
    df.to_csv(PARKING_FILE, index=False)


def save_history(history_df):
    history_df.to_csv(HISTORY_FILE, index=False)


def find_car(cars, number):
    for c in cars:
        if c.number == number:
            return c
    return None


def show_slots(cars):
    print("\nSlot Status:")
    taken = [c.slot for c in cars]
    for s in SLOTS:
        if s in taken:
            print(f"  {s} -> taken")
        else:
            print(f"  {s} -> free")


def park_car(cars):
    number = input("Car number: ").strip().upper()

    if number == "":
        print("You didn't enter anything.")
        return cars

    if find_car(cars, number):
        print("This car is already in the system.")
        return cars

    show_slots(cars)
    slot = input("Which slot do you want? ").strip().upper()

    if slot not in SLOTS:
        print("That's not a valid slot.")
        return cars

    taken = [c.slot for c in cars]
    if slot in taken:
        print("Slot already taken, pick another one.")
        return cars

    entry = time.strftime("%Y-%m-%d %H:%M:%S")

    # create a Car object and add it to the list
    new_car = Car(number, slot, entry)
    cars.append(new_car)
    save_parked(cars)

    print(f"Done! {number} parked at {slot}.")
    return cars


def remove_car(cars, history_df):
    number = input("Car number to remove: ").strip().upper()

    car = find_car(cars, number)
    if car is None:
        print("Car not found.")
        return cars, history_df

    # calculate how long it was parked
    entry_ts = time.mktime(time.strptime(car.entry_time, "%Y-%m-%d %H:%M:%S"))
    exit_ts = time.time()
    exit_str = time.strftime("%Y-%m-%d %H:%M:%S")

    hours_exact = (exit_ts - entry_ts) / 3600
    hours = math.ceil(hours_exact)  # round up, even 10 mins = 1 hour
    fee = hours * RATE

    # create a record object just to print the bill 
    record = ParkingRecord(car.number, car.slot, car.entry_time, exit_str, hours, fee)
    record.show_bill()

    hist_row = pd.DataFrame([{
        "car": car.number,
        "slot": car.slot,
        "entry_time": car.entry_time,
        "exit_time": exit_str,
        "hours": hours,
        "fee": fee
    }])
    history_df = pd.concat([history_df, hist_row], ignore_index=True)
    save_history(history_df)

    cars.remove(car)
    save_parked(cars)

    return cars, history_df


def show_parked(cars):
    if len(cars) == 0:
        print("No cars right now.")
    else:
        print("\nCurrently parked:")
        for c in cars:
            c.show()


def show_history(history_df):
    if history_df.empty:
        print("No history yet.")
    else:
        print("\nHistory:")
        print(history_df.to_string(index=False))


def search_car(cars, history_df):
    number = input("Enter car number: ").strip().upper()
    found = False

    car = find_car(cars, number)
    if car:
        print("\nCurrently parked:")
        car.show()
        found = True

    hist = history_df[history_df["car"] == number]
    if not hist.empty:
        print("\nPast visits:")
        print(hist.to_string(index=False))
        found = True

    if not found:
        print("No record found.")


def main():
    print("Parking System")

    cars = load_parked()
    history_df = load_history()

    while True:
        print("\n1. Park a car")
        print("2. Remove a car")
        print("3. View parked cars")
        print("4. View history")
        print("5. Search a car")
        print("6. Show slots")
        print("7. Exit")

        choice = input("Choice: ").strip()

        if choice == "1":
            cars = park_car(cars)
        elif choice == "2":
            cars, history_df = remove_car(cars, history_df)
        elif choice == "3":
            show_parked(cars)
        elif choice == "4":
            show_history(history_df)
        elif choice == "5":
            search_car(cars, history_df)
        elif choice == "6":
            show_slots(cars)
        elif choice == "7":
            print("Thank you,Bye!")
            break
        else:
            print("Invalid, try again.")


main()