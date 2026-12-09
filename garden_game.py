class Plant:
    def __init__(self, name, cost, harvest_value, growth_time):
        self.name = name
        self.cost = cost
        self.harvest_value = harvest_value
        self.growth_time = growth_time
        self.current_growth = 0

    def water(self):
        if self.current_growth < self.growth_time:
            self.current_growth += 1
            print(f"{self.name} watered! Growth: {self.current_growth}/{self.growth_time}")
        else:
            print(f"{self.name} is already fully grown and ready to harvest!")

    def is_ready(self):
        return self.current_growth >= self.growth_time


class GameLogic:
    def __init__(self, starting_coins=50):
        self.coins = starting_coins
        self.current_plant = None

    def buy_plant(self, plant):
        if self.current_plant is not None:
            print(f"You already have a {self.current_plant.name} growing! Harvest it before buying another.")
            return

        if self.coins >= plant.cost:
            self.coins -= plant.cost
            self.current_plant = plant
            print(f"Bought a {plant.name} for {plant.cost} coins. Remaining coins: {self.coins}")
        else:
            needed = plant.cost - self.coins
            print(f"Need {needed} more coins to buy {plant.name}.")

    def water_plant(self):
        if not self.current_plant:
            print("You don't have any plant to water! Buy one first.")
            return
        self.current_plant.water()

    def sell_plant(self):
        if not self.current_plant:
            print("You have no plant to harvest or sell!")
            return

        if self.current_plant.is_ready():
            self.coins += self.current_plant.harvest_value
            print(f"Harvested and sold {self.current_plant.name} for {self.current_plant.harvest_value} coins! Total coins: {self.coins}")
            self.current_plant = None
        else:
            print(f"{self.current_plant.name} is not fully grown yet ({self.current_plant.current_growth}/{self.current_plant.growth_time}). Keep watering it!")


# Plant catalog definition: (Name, Cost, Harvest Value, Growth Steps)
CATALOG = {
    1: ("Curry Leaf", 50, 120, 3),
    2: ("Basil", 30, 80, 2),
    3: ("Mint", 20, 50, 1),
    4: ("Strawberry", 100, 200, 5)
}

game = GameLogic(starting_coins=50)

while True:
    print(f"\n--- Coins: {game.coins} ---")
    print("1. Buy a Plant")
    print("2. Water Current Plant")
    print("3. Harvest & Sell Current Plant")
    print("4. Exit")

    try:
        player_choice = int(input("Choose an action (1-4): "))

        if player_choice == 1:
            print("\nAvailable Plants:")
            for key, (name, cost, val, time) in CATALOG.items():
                print(f"{key}. {name} (Cost: {cost}, Growth Steps: {time}, Harvest Value: {val})")
            
            buy_choice = int(input("Select a plant to buy (1-4): "))
            if buy_choice in CATALOG:
                name, cost, val, time = CATALOG[buy_choice]
                new_plant = Plant(name, cost, val, time)
                game.buy_plant(new_plant)
            else:
                print("Invalid plant choice.")

        elif player_choice == 2:
            game.water_plant()

        elif player_choice == 3:
            game.sell_plant()

        elif player_choice == 4:
            print("Thanks for playing!")
            break
        else:
            print("Please enter a number between 1 and 4.")

    except ValueError:
        print("Invalid input. Please enter a number.")