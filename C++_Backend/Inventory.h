#pragma once
#include "json.hpp"
#include <fstream>
#include <vector>
#include <algorithm> 
#include <iostream>
#include <iomanip>
#include "Item.h"
#include "Weapon.h" 
#include "Potion.h"
#include "CraftingMaterial.h"
#include "Food.h" 

// Клас Інвентар: керує списком предметів та статистикою гравця
class Inventory {
private:
    std::vector<Item*> items; 
    int capacity; 
    
    int playerHP = 100;
    int maxHP = 100;
    int playerDamage = 10; 

public:
    Inventory(int capacity) : capacity(capacity) {}

    ~Inventory() { for (Item* item : items) { delete item; } }
    
    void setStats(int hp, int dmg) {
        playerHP = hp;
        playerDamage = dmg;
    }

    bool hasSpaceFor(int count) {
        return (items.size() + count) <= capacity;
    }

    // Додавання предмета
    bool addItem(Item* newItem) {
        if (newItem->isStackable()) {
            for (Item* existingItem : items) {
                if (existingItem->getName() == newItem->getName()) {
                    existingItem->addCount(newItem->getCount()); 
                    delete newItem; 
                    return true;
                }
            }
        }
        if (items.size() < capacity) {
            items.push_back(newItem); 
            return true;
        }
        delete newItem;
        return false;
    }

    // Видалення певної кількості предметів за назвою (для крафту)
    void removeItems(std::string name, int countToRemove) {
        for (int i = items.size() - 1; i >= 0; i--) {
            if (items[i]->getName() == name) {
                int currentCount = items[i]->getCount();
                if (currentCount > countToRemove) {
                    items[i]->setCount(currentCount - countToRemove); 
                    return; 
                } else {
                    countToRemove -= currentCount;
                    delete items[i]; 
                    items.erase(items.begin() + i); 
                    if (countToRemove <= 0) return;
                }
            }
        }
    }

    // Видалення предмета за індексом (коли гравець натискає DROP)
    void removeItemAtIndex(int index, int countToRemove) {
        if (index < 0 || index >= items.size()) return;
        
        Item* item = items[index];
        
        if (item->getType() == "Weapon") {
            if (item->getValue() == playerDamage) {
                bool hasAnotherWeapon = false;
                for (int i = 0; i < items.size(); i++) {
                    if (i != index && items[i]->getType() == "Weapon" && items[i]->getValue() == playerDamage) {
                        hasAnotherWeapon = true;
                        break;
                    }
                }
                if (!hasAnotherWeapon) {
                    playerDamage = 10;
                }
            }
        }
        
        int currentCount = item->getCount();
        if (currentCount > countToRemove) {
            item->setCount(currentCount - countToRemove);
        } else {
            delete item;
            items.erase(items.begin() + index);
        }
    }

    // Використання предмета (USE)
    std::string useItemAtIndex(int index) {
        if (index < 0 || index >= items.size()) return "";
        
        Item* item = items[index];
        
        if ((item->getType() == "Potion" || item->getType() == "Food") && playerHP >= maxHP) {
            return "Fail: HP is already full!";
        }
        
        std::string msg = item->use(); 
        int val = item->getValue();    

        if (item->getType() == "Potion" || item->getType() == "Food") {
            playerHP += val;
            if (playerHP > maxHP) playerHP = maxHP;
            removeItemAtIndex(index, 1); 
        }
        else if (item->getType() == "Weapon") {
            playerDamage = val; 
        }

        return msg;
    }
    
    // Перевірка наявності ресурсів (для крафту)
    bool hasItem(std::string name, int requiredCount) {
        int foundCount = 0;
        for (Item* item : items) {
            if (item->getName() == name) foundCount += item->getCount();
        }
        return foundCount >= requiredCount;
    }

    // --- СОРТУВАННЯ ---

    // Сортування за назвою (A-Z)
    void sortItemsByName() {
        std::sort(items.begin(), items.end(), [](Item* a, Item* b) {
            return a->getName() < b->getName();
        });
    }

    // Сортування за типом (Weapon, Potion, Material...)
    void sortItemsByType() {
        std::sort(items.begin(), items.end(), [](Item* a, Item* b) {
            if (a->getType() != b->getType()) {
                return a->getType() < b->getType();
            }
            return a->getName() < b->getName();
        });
    }

    // Сортування за вагою (від важчого до легшого)
    void sortItemsByWeight() {
        std::sort(items.begin(), items.end(), [](Item* a, Item* b) {
            if (a->getWeight() != b->getWeight()) {
                return a->getWeight() > b->getWeight(); 
            }
            return a->getName() < b->getName();
        });
    }

    // Збереження стану гри у файл JSON 
    void saveToFile(std::string filename, std::string lastMessage = "") {
        nlohmann::json j;
        j["capacity"] = capacity;
        j["itemCount"] = items.size();
        j["message"] = lastMessage;
        
        j["player"]["hp"] = playerHP;
        j["player"]["max_hp"] = maxHP;
        j["player"]["damage"] = playerDamage;
        
        nlohmann::json itemArray = nlohmann::json::array();
        for (const Item* item : items) {
            nlohmann::json itemObj;
            itemObj["name"] = item->getName();
            itemObj["type"] = item->getType();
            itemObj["weight"] = item->getWeight();
            itemObj["icon"] = item->getIconPath();
            itemObj["description"] = item->getDescription();
            itemObj["count"] = item->getCount();
            itemObj["value"] = item->getValue(); 
            itemArray.push_back(itemObj);
        }
        j["items"] = itemArray;
        
        std::ofstream o(filename);
        o << std::setw(4) << j << std::endl;
    }

    Item* getItem(int index) {
        if (index >= 0 && index < items.size()) {
            return items[index];
        }
        return nullptr;
    }
};