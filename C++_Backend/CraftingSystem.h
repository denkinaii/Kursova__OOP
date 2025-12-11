#pragma once
#include "Inventory.h"
#include "CraftingMaterial.h"
#include "Weapon.h"
#include "Potion.h"
#include "Food.h"
#include <string>

// Клас Системи Крафту
class CraftingSystem {
public:
std::string attemptCraft(std::string itemName, Inventory* inventory) {
        
        // --- БАЗОВІ ---
        if (itemName == "Stick") {
            if (inventory->hasItem("Wood", 2)) {
                inventory->removeItems("Wood", 2);
                inventory->addItem(new CraftingMaterial("Stick", "Tool handle.", 1, "img/stick.png"));
                inventory->addItem(new CraftingMaterial("Stick", "Tool handle.", 1, "img/stick.png"));
                return "Success: Crafted 2 Sticks!";
            } else return "Fail: Need 2 Wood to craft Sticks.";
        }
        
        // --- ІНСТРУМЕНТИ ---
        else if (itemName == "Axe") {
            if (inventory->hasItem("Wood", 3)) {
                inventory->removeItems("Wood", 3);
                inventory->addItem(new Weapon("Axe", "Wood cutter.", 15, 10, "img/axe.png"));
                return "Success: Crafted Axe!";
            } else return "Fail: Need 3 Wood to craft Axe.";
        }
        
        else if (itemName == "Iron Pickaxe") {
             if (!inventory->hasItem("Stick", 2)) return "Fail: Need 2 Sticks.";
             if (!inventory->hasItem("Iron Ore", 3)) return "Fail: Need 3 Iron Ore.";
             
             inventory->removeItems("Stick", 2);
             inventory->removeItems("Iron Ore", 3);
             inventory->addItem(new Weapon("Iron Pickaxe", "Mining tool.", 8, 15, "img/iron_pickaxe.png"));
             return "Success: Crafted Iron Pickaxe!";
        }
        
        // --- ЗБРОЯ ---
        else if (itemName == "Sword") { 
            if (inventory->hasItem("Wood", 2)) {
                inventory->removeItems("Wood", 2);
                inventory->addItem(new Weapon("Wooden Sword", "Basic weapon.", 5, 5, "img/wood_sword.png"));
                return "Success: Crafted Wooden Sword!";
            } else return "Fail: Need 2 Wood.";
        }
        
        else if (itemName == "Diamond Sword") {
            if (!inventory->hasItem("Stick", 1)) return "Fail: Need 1 Stick.";
            if (!inventory->hasItem("Diamond", 2)) return "Fail: Need 2 Diamonds.";

            inventory->removeItems("Stick", 1);
            inventory->removeItems("Diamond", 2);
            inventory->addItem(new Weapon("Diamond Sword", "God tier.", 5, 50, "img/diamond_sword.png"));
            return "Success: Crafted Diamond Sword!";
        }
        
        else if (itemName == "Gold Sword") {
            if (!inventory->hasItem("Stick", 1)) return "Fail: Need 1 Stick.";
            if (!inventory->hasItem("Gold Ingot", 2)) return "Fail: Need 2 Gold Ingots.";

            inventory->removeItems("Stick", 1);
            inventory->removeItems("Gold Ingot", 2);
            inventory->addItem(new Weapon("Gold Sword", "Shiny but soft.", 8, 15, "img/gold_sword.png"));
            return "Success: Crafted Gold Sword!";
        }

        else if (itemName == "Bow") {
            if (!inventory->hasItem("Stick", 3)) return "Fail: Need 3 Sticks.";
            if (!inventory->hasItem("String", 2)) return "Fail: Need 2 Strings.";

            inventory->removeItems("Stick", 3);
            inventory->removeItems("String", 2);
            inventory->addItem(new Weapon("Bow", "Ranged weapon.", 3, 12, "img/bow.png"));
            return "Success: Crafted Bow!";
        }
        
        else if (itemName == "Torch") {
            if (!inventory->hasItem("Stick", 1)) return "Fail: Need 1 Stick.";
            if (!inventory->hasItem("Coal", 1)) return "Fail: Need 1 Coal.";
            
            inventory->removeItems("Stick", 1);
            inventory->removeItems("Coal", 1);
            for(int i=0; i<4; i++) 
                inventory->addItem(new CraftingMaterial("Torch", "Light source.", 1, "img/torch.png"));
            return "Success: Crafted 4 Torches!";
        }
        
        else if (itemName == "Leather Helmet") {
            if (inventory->hasItem("Leather", 5)) {
                inventory->removeItems("Leather", 5);
                inventory->addItem(new CraftingMaterial("Leather Helmet", "Basic armor.", 2, "img/leather_helmet.png"));
                return "Success: Crafted Leather Helmet!";
            } else return "Fail: Need 5 Leather.";
        }
        
        // --- ЇЖА ---
        else if (itemName == "Bread") {
            if (inventory->hasItem("Wheat", 3)) {
                inventory->removeItems("Wheat", 3);
                inventory->addItem(new Food("Bread", "Freshly baked.", 1, 10, "img/bread.png"));
                return "Success: Crafted Bread!";
            } else return "Fail: Need 3 Wheat.";
        }

        else if (itemName == "Stew") {
             if (!inventory->hasItem("Mushroom", 2)) return "Fail: Need 2 Mushrooms.";
             if (!inventory->hasItem("Bowl", 1)) return "Fail: Need 1 Bowl.";
             
             inventory->removeItems("Mushroom", 2);
             inventory->removeItems("Bowl", 1);
             inventory->addItem(new Food("Stew", "Hot meal.", 1, 20, "img/stew.png"));
             return "Success: Crafted Stew!";
        }

        else if (itemName == "Golden Apple") {
             if (!inventory->hasItem("Apple", 1)) return "Fail: Need 1 Apple.";
             if (!inventory->hasItem("Gold Ingot", 8)) return "Fail: Need 8 Gold Ingots.";
             
             inventory->removeItems("Apple", 1);
             inventory->removeItems("Gold Ingot", 8);
             inventory->addItem(new Food("Golden Apple", "Full heal!", 2, 100, "img/golden_apple.png"));
             return "Success: Crafted Golden Apple!";
        }
        
        return "Error: Unknown recipe.";
    }
};