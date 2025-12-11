#include "Inventory.h"
#include "json.hpp" 
#include <fstream>
#include <iostream>
#include "CraftingSystem.h"
#include "CraftingMaterial.h"
#include "Weapon.h"
#include "Potion.h"
#include "Food.h"

using json = nlohmann::json;

Item* createItemByName(std::string name, int count) {
    Item* newItem = nullptr;
    
    // --- МАТЕРІАЛИ ---
    if (name == "Wood") newItem = new CraftingMaterial("Wood", "Basic resource.", 1, "img/wood.png");
    else if (name == "Stone") newItem = new CraftingMaterial("Stone", "Basic resource.", 2, "img/stone.png");
    else if (name == "Iron Ore") newItem = new CraftingMaterial("Iron Ore", "Heavy metal.", 3, "img/iron_ore.png");
    else if (name == "Gold Ore") newItem = new CraftingMaterial("Gold Ore", "Precious metal.", 3, "img/gold_ore.png");
    else if (name == "Diamond") newItem = new CraftingMaterial("Diamond", "Rare gem.", 1, "img/diamond.png");
    else if (name == "Coal") newItem = new CraftingMaterial("Coal", "Fuel.", 1, "img/coal.png");
    else if (name == "String") newItem = new CraftingMaterial("String", "Material.", 1, "img/string.png");
    else if (name == "Leather") newItem = new CraftingMaterial("Leather", "Material.", 1, "img/leather.png");
    else if (name == "Gold Ingot") newItem = new CraftingMaterial("Gold Ingot", "Shiny.", 2, "img/gold_ingot.png");
    else if (name == "Iron Ingot") newItem = new CraftingMaterial("Iron Ingot", "Strong metal.", 2, "img/iron_ingot.png");
    else if (name == "Stick") newItem = new CraftingMaterial("Stick", "Tool handle.", 1, "img/stick.png");
    else if (name == "Wheat") newItem = new CraftingMaterial("Wheat", "Crop.", 1, "img/wheat.png");
    else if (name == "Mushroom") newItem = new CraftingMaterial("Mushroom", "Fungus.", 1, "img/mushroom.png");
    else if (name == "Bowl") newItem = new CraftingMaterial("Bowl", "Container.", 1, "img/bowl.png");
    
    // --- ЇЖА ---
    else if (name == "Apple") newItem = new Food("Apple", "Food.", 1, 5, "img/apple.png");
    else if (name == "Bread") newItem = new Food("Bread", "Food.", 1, 10, "img/bread.png");
    else if (name == "Steak") newItem = new Food("Steak", "Food.", 1, 20, "img/steak.png");
    else if (name == "Stew") newItem = new Food("Stew", "Hot meal.", 1, 20, "img/stew.png");
    else if (name == "Golden Apple") newItem = new Food("Golden Apple", "Magic fruit.", 2, 100, "img/golden_apple.png");

    // --- ЗБРОЯ ТА ІНСТРУМЕНТИ ---
    else if (name == "Axe") newItem = new Weapon("Axe", "Tool.", 15, 10, "img/axe.png");
    else if (name == "Iron Pickaxe") newItem = new Weapon("Iron Pickaxe", "Mining tool.", 8, 15, "img/iron_pickaxe.png");
    else if (name == "Wooden Sword") newItem = new Weapon("Wooden Sword", "Weak weapon.", 5, 5, "img/wood_sword.png");
    else if (name == "Stone Sword") newItem = new Weapon("Stone Sword", "Okay weapon.", 6, 15, "img/stone_sword.png");
    else if (name == "Iron Sword") newItem = new Weapon("Iron Sword", "Good weapon.", 8, 25, "img/iron_sword.png");
    else if (name == "Gold Sword") newItem = new Weapon("Gold Sword", "Flashy weapon.", 8, 15, "img/gold_sword.png");
    else if (name == "Diamond Sword") newItem = new Weapon("Diamond Sword", "OP weapon.", 5, 50, "img/diamond_sword.png");
    else if (name == "Bow") newItem = new Weapon("Bow", "Ranged.", 3, 12, "img/bow.png");

    // --- БРОНЯ (як матеріал) ---
    else if (name == "Leather Helmet") newItem = new CraftingMaterial("Leather Helmet", "Basic armor.", 2, "img/leather_helmet.png");
    else if (name == "Torch") newItem = new CraftingMaterial("Torch", "Light source.", 1, "img/torch.png");

    if (newItem != nullptr) newItem->setCount(count);
    return newItem;
}

// Функція завантаження інвентарю з файлу
bool loadInventoryFromFile(Inventory& inventory, std::string filename) {
    std::ifstream f(filename);
    if (!f.is_open()) return false;
    try {
        json j = json::parse(f);
        if (j.contains("player")) {
            int hp = j["player"].value("hp", 100);
            int dmg = j["player"].value("damage", 1);
            inventory.setStats(hp, dmg);
        }
        for (auto& itemJson : j["items"]) {
            std::string name = itemJson["name"];
            int count = itemJson.value("count", 1);
            
            Item* newItem = createItemByName(name, count);

            if (newItem != nullptr) {
                inventory.addItem(newItem);
            }
        }
        return true;
    } catch (std::exception& e) { return false; }
}

void handle_command(Inventory& inventory) {
    std::ifstream f("command.json");
    if (!f.is_open()) return;

    std::string resultMessage = ""; 

    try {
        json command_data = json::parse(f);
        
        if (command_data.contains("command")) {
            std::string command = command_data["command"];
            CraftingSystem crafter;

            // --- СОРТУВАННЯ ---
            if (command == "sort_by_name") { inventory.sortItemsByName(); resultMessage = "Sorted by Name."; }
            else if (command == "sort_by_type") { inventory.sortItemsByType(); resultMessage = "Sorted by Type."; }
            else if (command == "sort_by_weight") { inventory.sortItemsByWeight(); resultMessage = "Sorted by Weight."; }

            // --- КРАФТИНГ ---
            else if (command == "craft") {
                std::string itemToCraft = command_data.value("item_name", "");
                resultMessage = crafter.attemptCraft(itemToCraft, &inventory);
            }
            else if (command == "craft_stick") resultMessage = crafter.attemptCraft("Stick", &inventory);

            else if (command == "use_item") {
                int index = command_data.value("index", -1);
                if (index != -1) resultMessage = inventory.useItemAtIndex(index);
            }
            else if (command == "delete_item") {
                int index = command_data.value("index", -1);
                if (index != -1) {
                    inventory.removeItemAtIndex(index, 1); 
                    resultMessage = "Item dropped.";
                }
            }
            
            // --- ADMIN: ADD ITEM ---
            else if (command == "add_item") {
                std::string name = command_data.value("name", "Wood");
                int count = command_data.value("count", 1);
                Item* newItem = createItemByName(name, count);
                
                if (newItem != nullptr) {
                    if (inventory.addItem(newItem)) {
                        resultMessage = "Admin: Added " + std::to_string(count) + " " + name;
                    } else resultMessage = "Admin: Inventory Full!";
                } else resultMessage = "Admin: Unknown item '" + name + "'";
            }
        }
    } catch (json::parse_error& e) { resultMessage = "Error: JSON fail."; }
    
    f.close(); 
    std::remove("command.json");
    
    inventory.saveToFile("inventory_state.json", resultMessage);
}

int main() {
    Inventory inventory(40); 
    bool loaded = loadInventoryFromFile(inventory, "inventory_state.json");

    if (!loaded) {
        inventory.setStats(50, 10);
        // --- БАЗОВІ РЕСУРСИ ---
        inventory.addItem(createItemByName("Wood", 10));
        inventory.addItem(createItemByName("Stone", 5));
        inventory.addItem(createItemByName("Iron Ore", 5));
        inventory.addItem(createItemByName("Coal", 5));
        inventory.addItem(createItemByName("String", 4));
        inventory.addItem(createItemByName("Leather", 5));
        inventory.addItem(createItemByName("Gold Ingot", 4));
        inventory.addItem(createItemByName("Diamond", 3));
        inventory.addItem(createItemByName("Wheat", 3));    
        inventory.addItem(createItemByName("Mushroom", 2));  
        inventory.addItem(createItemByName("Bowl", 1));     
        
        // --- ЇЖА ---
        inventory.addItem(createItemByName("Apple", 3));
        inventory.addItem(createItemByName("Bread", 2));
        
        inventory.saveToFile("inventory_state.json", "New game! Full starter kit added.");
    }

    handle_command(inventory);
    return 0;
}