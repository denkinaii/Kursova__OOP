#pragma once
#include <string>
#include <iostream>

// Абстрактний базовий клас Item.
// Від нього спадкуються всі інші (Weapon, Food, Potion), сам по собі створений бути не може.
class Item {
protected:
    std::string name;
    std::string description;
    int weight;
    std::string iconPath;
    int count;
    bool stackable; 

public:
    Item(std::string name, std::string desc, int weight, std::string iconPath, bool stackable = true)
        : name(name), description(desc), weight(weight), iconPath(iconPath), stackable(stackable), count(1) {}

    virtual ~Item() {}

    std::string getName() const { return name; }
    std::string getDescription() const { return description; }
    int getWeight() const { return weight; }
    std::string getIconPath() const { return iconPath; }
    int getCount() const { return count; }
    void setCount(int c) { count = c; }
    void addCount(int c) { count += c; }
    bool isStackable() const { return stackable; }

   
    virtual std::string getType() const = 0;

    virtual std::string use() = 0;
    
    virtual int getValue() const { return 0; } 
};