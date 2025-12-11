#pragma once
#include "Item.h"

// Клас Зілля: спадкується від Item, представляє відновлювальні предмети
class Potion : public Item {
private:
    int healAmount;

public:
    //передаю true у базовий клас, бо зілля можна стакати (групувати в один слот)
    Potion(std::string name, std::string desc, int weight, int healAmount, std::string iconPath)
        : Item(name, desc, weight, iconPath, true), healAmount(healAmount) {}

    std::string getType() const override { return "Potion"; }
    std::string use() override {
        return "Drank " + name + ". +" + std::to_string(healAmount) + " HP!";
    }
    int getValue() const override { return healAmount; }
};