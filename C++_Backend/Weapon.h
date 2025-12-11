#pragma once
#include "Item.h"

// Клас Зброя: спадкується від базового класу Item
class Weapon : public Item {
private:
    int damage; 

public:
    Weapon(std::string name, std::string desc, int weight, int damage, std::string iconPath)
        : Item(name, desc, weight, iconPath, false), damage(damage) {}

    std::string getType() const override { return "Weapon"; }
    std::string use() override {
        return "Equipped " + name + "! Attack is now " + std::to_string(damage);
    }
    int getValue() const override { return damage; }
};