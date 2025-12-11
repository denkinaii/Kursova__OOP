#pragma once
#include "Item.h"

// Клас Їжа: спадкується від Item, представляє їстівні предмети
class Food : public Item {
private:
    int nutrition; 

public:
    // їжа стакається (наприклад, 10 яблук в одному слоті)
    Food(std::string name, std::string desc, int weight, int nutrition, std::string iconPath)
        : Item(name, desc, weight, iconPath, true), nutrition(nutrition) {}

    std::string getType() const override { return "Food"; }
    std::string use() override {
        return "Ate " + name + ". +" + std::to_string(nutrition) + " HP!";
    }

    int getValue() const override { return nutrition; }
};