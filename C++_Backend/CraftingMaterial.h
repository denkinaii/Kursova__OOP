#pragma once
#include "Item.h"

// Клас Матеріалу: спадкується від Item, використовується як інгредієнт для крафту
class CraftingMaterial : public Item {
public:
    // матеріали (дерево, руда) завжди стакаються (групуються в слот)
    CraftingMaterial(std::string name, std::string desc, int weight, std::string iconPath)
        : Item(name, desc, weight, iconPath, true) {} 

    std::string getType() const override {
        return "Material";
    }
    std::string use() override {
        return "You looked at " + name + ". It's just a material.";
    }
};