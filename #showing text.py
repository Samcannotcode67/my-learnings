#showing text

print("Hello, world") #prints a message to the console

#Using Variables 
player_Name = "John"
player_Health = 100
Is_Dead = False

#Day 1 Hands-on Exercise

shop_Item = "Sword"
shop_Item_Price = 100
in_stock = True
print("Welcome to the shop! We have a", shop_Item, "for sale for", shop_Item_Price)

#math and string formaatting
base_damage = 10
multiplier = 2
total_damage = base_damage + multiplier
total_damage *= 2
print(f"the total damage is {total_damage}")

#using fucntions

def greet_player(name):
    print(f"Hello, {name}!, Welcome to the game!")

greet_player("John")

#using loops

for _ in range(5):
    print(f"Loop Number: {_}")
player_health = 100
while player_health > 0:
    print(f"Player Health : {player_health}")
    player_health -= 10
    if player_health <= 0:
        Is_dead = True
        print(f"Player has {player_health} health and {Is_dead}")


#day 2 hands on excercise

import random

def chestopen(chestnumber):
    chestRarity = random.randint(1,100)
    if chestRarity >= 70:
        ChestType = "Legendary"
        Reward = 100
        return ChestType, Reward
    elif chestRarity >= 50:
        ChestType = "Epic"
        Reward = 75
        return ChestType, Reward 
    elif chestRarity >= 20:
        ChestType = "Rare"
        Reward = 50
        return ChestType, Reward
    else:
        ChestType = "Common"
        Reward = 10
        return ChestType, Reward

total_coins = 0
for i in range(5):
     Rarity, Coins = chestopen(i)
     total_coins += Coins
     print(f"You have opened a {Rarity} Chest, {Coins} coins recieved")
print(f"You have a total amount of {total_coins} coins")

#another exercise

player_coins = random.randint(1, 100)
item_cost = 75
if player_coins >= item_cost:
    player_coins -= item_cost
    print(f"player has purchased the item for {item_cost} coins and has {player_coins} coins left")
else:
    missing_coins = item_cost - player_coins
    print(f"PLayer needs {missing_coins} coins to purchase this item")

#loop exercise
import time
for _ in range(4):
    print(f"Charging Engine {_}")
    time.sleep(1)
    
print("Engine Fully charge")

fuel = 0
while fuel < 0:
    fuel += 25
    print(f"Refueling{fuel}%")

#functions exercise
def TakeDamage(Current_Health, DamageAmount):
    DamageAmount -= Current_Health
    return DamageAmount

def CheckStatus(health):
    if health <= 0:
        return("Player is dead")
    else:
        return(f"player is alive with {health} health left")

my_health = 100
my_health = TakeDamage(my_health, 40)

finalStatus = CheckStatus(my_health)
print(finalStatus)

#mini project 1
def calculate_damage(base_power):
    crit_roll = random.randint(1, 100)
    if crit_roll >= 70 :
        finaldamage = base_power * 2
        return finaldamage, True
    else:
        return base_power, False

player_base_power = 25
for i in range(1, 6):
    damage, is_crit = calculate_damage(player_base_power)
    if is_crit:
        print(f"ATTCAK NO.{i}: CRITICAL HIT!!! Dealt {damage} damge.")
    else:
        print(f"ATTACK NO.{i}: dealt {damage} damage.")

#creating lists
weapons = ["Sword", "Shield", "Dagger"]
print(weapons[0])
print(weapons[2])
weapons.append("potion")
print(weapons[3])
Weapons_Number = len(weapons)
print(Weapons_Number)

#arrays exercise
backpack = ["Apple", "Water", "Compass"]
print(f"the player has {backpack[1]}")
backpack.append("Flashlight")
print(f"player has obtains {backpack[3]}")
backpack.remove("Water")
final_number_of_items = len(backpack)
print(f"player has {final_number_of_items} items in their backpack")

#dictionaries
current_shift = {
    "Number": 4,
    "Customer_needed":5,
    "Is_complete":False
}
print(current_shift["Number"])

player_stats = {
    "Health": 100,
    "Is_dead": False
}
player_stats["Health"] = 75
player_stats["Mana"] = 50
print(f"Player now has {player_stats['Mana']} Mana")

#dictionary excercise

equipped_pet = {
    "Name": "Sparky",
    "Level": 1,
    "Type": "Dragon"
}

print(f"Player has equipped a {equipped_pet['Type']} named {equipped_pet['Name']}!")
equipped_pet["Level"] += 1
equipped_pet["Special_move"] = "Fireball"
print(f"{equipped_pet['Name']} has leveled up to level {equipped_pet['Level']} and learnt {equipped_pet['Special_move']}")

#nested dictionaries

PlantManager = {
    "Tomato": {
        "BuyPrice": 110,
        "GrowthTime": 5

    },
    "Apple": {
        "BuyPrice": 750,
        "GrowthTime":10
    }
}
print(f"An apple seed costs {PlantManager['Apple']['BuyPrice']} Gold")
PlantManager["Tomato"]["GrowthTime"] -= 2
print(f"Player bougth a fertilizer! Tomato now grows in {PlantManager['Tomato']['GrowthTime']} Seconds")

#making scripts interactive
player_name = input("Enter Your name: ")
print(f"Welcome, {player_name}!")

player_level = int(input("Enter you level: "))
next_level = player_level + 1
print(f"You only need 100 xp to reach level{next_level}!")

#exercise

secret_passcode = 4761
player_guess = int(input("Please enter password: "))
print("Checking passsword...")
time.sleep(2)
if player_guess == secret_passcode:
    print("Player has opened the vault")
else:
    print("Access Denied")

#safety network

bank_balance = 500
try:
    withdrawal_amount = int(input("How much would you like to withdraw?"))
    bank_balance -= withdrawal_amount
    print(f"withdrawal successful! withdrew {withdrawal_amount}")
except ValueError:
    print("Transaction failed. Please enter numbers only")

#classes
class potion:
    def __init__(self, potionName, healAmount):
        self.Name = potionName
        self.healing = healAmount
small_potion = potion("Minor Health", 25)
big_potion = potion("Mega Elixir", 100)
print(f"the {small_potion.Name} heals for {small_potion.healing} HP.")

#exercise

class player:
    def __init__(self, playerName, playerRole):
        self.name = playerName
        self.Role = playerRole
        self.Health = 100
    def take_damage(self, damage_amount):
        self.Health -= damage_amount
        print(f"{self.name} took {damage_amount} damage! Health is now {self.Health}")

Hero = player("Alex", "Knight")
Hero.take_damage(35)

#project

class plant:
    def __init__(self, name, growth_time, harvest_value):
        self.name = name
        self.growth_time = growth_time
        self.harvest_value = harvest_value
        self.current_growth = 0
    def water(self):
        self.current_growth += 1
        print(f"{self.name} has been watered! Growth: {self.current_growth/self.growth_time}")
    def harvest(self):
        if self.current_growth > self.growth_time:
            print("Harvest successful!")
            return self.harvest_value
        else:
            print("Not ready to harvest yet!")
            return 0

player_gold = 50
print("Welcome to Green House tycoon! You have bought a Curry Leaf plant for 50 coins!")
player_gold -= 50
my_plant = plant("Curry Leaf", 3, 120)

while True:
    try:
        player_choice = int(input("Type 1 to Water, or 2 to Harvest: "))
        if player_choice == 1:
            my_plant.water()
        elif player_choice == 2:
            earned_gold = my_plant.harvest()
            if earned_gold > 0:
                player_gold += earned_gold
                break
            else:
                print("Invalid choice")
    except ValueError:
        print("Please type a number!")

 #another project
 
class vehicle:
    def __init__(self, vehicle_name, vehicle_type):
        self.name = vehicle_name
        self.type = vehicle_type
        self.currency = 0
        self.performance = 1
        self.attributes = []
    def drive(self):
        earnings = random.randint(15, 30) * self.performance
        self.currency += earnings
        print(f"City driving route complete! Earned {earnings}G. Total balance is {self.currency}G")
    def buy_upgrade(self, item_name, item_cost, is_performance):
        if self.currency > item_cost:
            self.currency -= item_cost
            if is_performance is True:
                self.performance += 1
            else:
                self.attributes.append(item_name)
                print(f"upgrade successful! You have installed {item_name}!")
        else:
            print("Not enough Curency")

my_ride = vehicle("Urban Drifter", "Basic commuter hatchback")
while True:
    try:
        choice = int(input("Type 1 to drive, 2 for clutchless shifter (100G), 3 For paint protection film (50G) and 4 to exit: "))
        if choice == 1:
            my_ride.drive()
        elif choice == 2:
            my_ride.buy_upgrade("Clutchless Shifter", 100, True)
        elif choice == 3:
            my_ride.buy_upgrade("Paint Protection Film", 50, False)
        elif choice == 4:
            print(f"Vehicle Performance: {my_ride.performance} Customizations: {my_ride.attributes}")
            break
        else:
            print("Invalid Choice")
    
    except ValueError:
        print("please enter a number")

class Weapon:
    def __init__(self, name, gun_damage, gun_type):
        self.name = name
        self.damage = gun_damage
        self.type = gun_type
        self.ammo = 10
        def shoot(self):
                self.ammo -= 1
                print("Shot fired! Ammo left: {self.ammo}!")            

class Plant:
    def __init__(self, name, growth_time, harvest_value):
        self.name = name
        self.time = growth_time
        self.harvest_value = harvest_value
        self.current_growth = 0
    def water(self):
        if self.current_growth < self.time:
            self.current_growth += 1
            print(f"{self.name} has been watered! Growth: {self.current_growth}/{self.time}")
        else:
            print(f"{self.name} is fully grown and ready to harvest!")

#garden game project
class Plant:
    def __init__(self, name, cost, harvest_value, time):
        self.name = name
        self.cost = cost
        self.value = harvest_value
        self.time = time
        self.currentgrowth = 0
    def water(self):
        if self.currentgrowth < self.time:
            self.currentgrowth += 1
            print(f"{self.name} has been watered! Growth: {self.currentgrowth}/{self.time}")
        else:
            print(f"Plant is fully grown and ready to harvesy")

            def is_ready(self):
                return self.currentgrowth >= self.time

class Gamelogic:
    def __init__(self, Gamecoins=50):
        self.coins = Gamecoins
        self.currentplant = None
    def buy_plant(self, plant):
        if self.currentplant is not None:
            print(f"You already have a {self.currentplant} plant growing! Harvest it before buying another one")
            return
        if self.coins > plant.cost:
            self.coins -= plant.cost
            self.currentplant = plant
            print(f"Bought a {self.currentplant} plant for {plant.cost} coins!")
        else:
            needed_coins = plant.cost - self.coins
            print(f"Not enough coins need {needed_coins} to buy this plant!")
    def water_plant(self):
        if not self.currentplant:
            print(f"Please buy a plant before watering it")
            return
        self.currentplant.water()
    def sell_plant(self):
        if not self.currentplant:
            print("You have no plant to harvest or sell!")
            return
        if self.currentplant.is_ready():
            self.coins += self.currentplant.harvest_value
            print(f"You have sold a {self.currentplant} and earned {self.currentplant.harvest_value} coins! Total coins: {self.coins}")
            self.currentplant = None
        else:
            print(f"{self.currentplant} is not fully grown. ({self.currentplant.currentgrowth}/{self.currentplant.time}) Keep watering it!")

CATALOG = {              #catalog format: name, cost, value, time
    1: ("Curry Leaf", 50, 100, 5), 
    2: ("Basil", 30, 50, 3),
    3: ("Cucumber", 20, 40, 3),
    4: ("Strawberry", 500, 750, 20),
    5: ("Mango", 550, 800, 20)
}

game = Gamelogic(Gamecoins=50)

while True:
    print(f"\n ----coins: {game.coins}----")
    print("1. Buy a plant")
    print("2. Harvest and sell current plant")
    print("Water current plant")
    print("4. EXIT")
    try:
        player_choice = int(input("Choose an action (1-4): "))
        if player_choice == 1:
            print("\n Available plant:")
            for key, (name, cost, val, Time) in CATALOG.items():
                print(f"{key}. {name} (cost: {cost}, value: {val}, time to grow: {Time})")

                buy_choice = int(input("Chose a plant"))
                if buy_choice in CATALOG:
                    name, cost, val, Time = CATALOG[buy_choice]
                    new_plant = Plant(name, cost, val, Time)
                    game.buy_plant(new_plant)
                else:
                    print("Invalid Choice")
        elif player_choice == 2:
            game.sell_plant()
        elif player_choice == 3:
            game.water_plant()
        elif player_choice == 4:
            print("Thanks for playing our game")
            break
        else:
            print("Please pick a number 1-4")
    except ValueError:
        print("Please type a number")

#Game development in python
import pygame
pygame.init()
window = pygame.display.set_mode((1280, 720))
Running = True

player_ship = pygame.Rect(615, 600, 50, 50)
ship_image = pygame.image.load("ship.png").convert_alpha()
ship_image = pygame.transform.scale(ship_image, (50, 50))
asteroid = pygame.Rect(615, 100, 40, 40)
clock = pygame.time.Clock()
while Running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        player_ship.x -= 5
    if keys[pygame.K_RIGHT]:
        player_ship.x += 5
    if keys[pygame.K_UP]:
        player_ship.y -= 5
    if keys[pygame.K_DOWN]:
        player_ship.y += 5
    window.fill((0, 0, 0))
    pygame.draw.rect(window, (255, 0, 0), asteroid)
    if player_ship.colliderect(asteroid):
        print("BOOM! Try again!")
        player_ship.x = 615
        player_ship.y = 600
    window.blit(ship_image, player_ship)
    pygame.display.flip()
    clock.tick(60)
pygame.quit()
