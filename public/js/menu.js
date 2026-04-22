// RestaurantOS Menu Data
// Organized by sections for display

const menuData = {
  section1: {
    name: "Main Menu",
    categories: [
      {
        category: "MOMO",
        items: [
          {
            name: "Steamed Momo",
            description: "Soft, fluffy steamed dumplings (7 or 5 pcs)",
            sizes: [
              { size: "7 pcs", price: 200 },
              { size: "5 pcs", price: 140 },
            ],
            tags: []
          },
          {
            name: "Fried Momo",
            description: "Crispy fried dumplings (7 or 5 pcs)",
            sizes: [
              { size: "7 pcs", price: 240 },
              { size: "5 pcs", price: 160 },
            ],
            tags: []
          },
          {
            name: "Special Momo",
            description: "Our signature special momo",
            price: 250,
            tags: ["Popular"]
          },
        ],
      },
      {
        category: "MEAT BOX",
        items: [
          { name: "Prime Meat Box", description: "Premium selected meat", price: 200, tags: [] },
          { name: "Naga Meat Box", description: "Spicy meat combination", price: 210, tags: ["Spicy"] },
          { name: "Barbie Q Meat Box", description: "BBQ flavored meat box", price: 230, tags: [] },
          { name: "Holice Special Meat Box", description: "Chef's special blend", price: 250, tags: ["Popular"] },
        ],
      },
      {
        category: "NACHOS",
        items: [
          { name: "Nachos", description: "Classic loaded nachos", price: 250, tags: [] },
          { name: "Mini Nachos", description: "Mini portion nachos", price: 170, tags: [] },
          { name: "Bbq Nachos", description: "BBQ flavored nachos", price: 300, tags: [] },
        ],
      },
      {
        category: "BURGER",
        items: [
          { name: "Chicken Supreme Burger", description: "Juicy chicken burger", price: 180, tags: [] },
          { name: "Crispy Chicken Burger", description: "Crispy fried chicken burger", price: 180, tags: [] },
          { name: "Chicken Caramel Burger", description: "Sweet caramel chicken burger", price: 230, tags: [] },
          { name: "Beef Signature", description: "Classic beef burger", price: 180, tags: [] },
          { name: "Beef Double Patty", description: "Double meat beef burger", price: 260, tags: [] },
        ],
      },
      {
        category: "SLIDER",
        items: [
          { name: "Slider", description: "Mini burger slider", price: 100, tags: [] },
          { name: "Naga Slider", description: "Spicy slider", price: 120, tags: ["Spicy"] },
          { name: "Cheesy Slider", description: "Cheese-loaded slider", price: 130, tags: [] },
        ],
      },
      {
        category: "RICE",
        items: [
          { name: "Rice Bowl", description: "Basic rice bowl", price: 160, tags: [] },
          { name: "Bbq Rice Bowl", description: "BBQ flavored rice", price: 170, tags: [] },
          { name: "Tandoori Rice Bowl", description: "Tandoori spiced rice", price: 190, tags: ["Spicy"] },
        ],
      },
      {
        category: "CHOWMEIN",
        items: [
          { name: "Chicken Chowmein", description: "Chicken noodles", price: 200, tags: [] },
          { name: "Vegetable Chowmein", description: "Mixed vegetable noodles", price: 150, tags: ["Veg"] },
          { name: "Special Chowmein", description: "Chef's special noodles", price: 230, tags: ["Popular"] },
        ],
      },
      {
        category: "PASTA",
        items: [
          { name: "Red Chili Pasta", description: "Spicy red sauce pasta", price: 220, tags: ["Spicy"] },
          { name: "White Creme Pasta", description: "Creamy white sauce pasta", price: 240, tags: [] },
          { name: "Oven Baked Pasta Large", description: "Large baked pasta", price: 320, tags: [] },
          { name: "Oven Baked Pasta Small", description: "Small baked pasta", price: 240, tags: [] },
        ],
      },
      {
        category: "PIZZA",
        items: [
          {
            name: "Chicken Classic Pizza",
            description: "Classic chicken pizza (6/9/12 inch)",
            sizes: [
              { size: "6 inch", price: 270 },
              { size: "9 inch", price: 440 },
              { size: "12 inch", price: 750 },
            ],
            tags: []
          },
          {
            name: "Bbq Temptation Pizza",
            description: "BBQ flavored pizza (6/9/12 inch)",
            sizes: [
              { size: "6 inch", price: 290 },
              { size: "9 inch", price: 470 },
              { size: "12 inch", price: 780 },
            ],
            tags: []
          },
          {
            name: "Chicken Supreme Pizza",
            description: "Supreme chicken pizza (6/9/12 inch)",
            sizes: [
              { size: "6 inch", price: 310 },
              { size: "9 inch", price: 520 },
              { size: "12 inch", price: 830 },
            ],
            tags: ["Popular"]
          },
          {
            name: "EL Mexicano Pizza",
            description: "Mexican style pizza (6/9/12 inch)",
            sizes: [
              { size: "6 inch", price: 290 },
              { size: "9 inch", price: 460 },
              { size: "12 inch", price: 780 },
            ],
            tags: []
          },
          {
            name: "Sausage Much Pizza",
            description: "Loaded with sausage (6/9/12 inch)",
            sizes: [
              { size: "6 inch", price: 300 },
              { size: "9 inch", price: 510 },
              { size: "12 inch", price: 820 },
            ],
            tags: []
          },
        ],
      },
      {
        category: "SUB SANDWICH",
        items: [
          { name: "Sub Sandwich", description: "Classic sub sandwich", price: 170, tags: [] },
          { name: "Naga Sub Sandwich", description: "Spicy sub sandwich", price: 190, tags: ["Spicy"] },
          { name: "Cheesey Sub Sandwich", description: "Cheese-loaded sub", price: 210, tags: [] },
        ],
      },
      {
        category: "SHAWARMA",
        items: [
          { name: "Fajita", description: "Grilled fajita wrap", price: 170, tags: [] },
          { name: "Chicken Shawarma", description: "Traditional chicken shawarma", price: 160, tags: [] },
        ],
      },
      {
        category: "CORN",
        items: [
          { name: "Sweet Corn", description: "Sweet corn snack", price: 130, tags: [] },
          { name: "Spicy Masala Corn", description: "Spiced corn snack", price: 140, tags: ["Spicy"] },
        ],
      },
      {
        category: "SIDES",
        items: [
          { name: "French Fry", description: "Classic french fries", price: 120, tags: [] },
          { name: "Chicken Popcorn", description: "Crispy chicken bites", price: 180, tags: [] },
        ],
      },
    ],
  },
  section2: {
    name: "Beverages & More",
    categories: [
      {
        category: "BEVERAGES",
        items: [
          { name: "Coca Cola", description: "Cold soft drink", price: 80, tags: [] },
          { name: "Iced Tea", description: "Refreshing iced tea", price: 100, tags: [] },
          { name: "Mango Lassi", description: "Sweet mango lassi", price: 120, tags: [] },
        ],
      },
      {
        category: "COFFEE",
        items: [
          { name: "Espresso", description: "Strong black coffee", price: 150, tags: [] },
          { name: "Cappuccino", description: "Creamy cappuccino", price: 180, tags: [] },
          { name: "Iced Coffee", description: "Cold coffee drink", price: 160, tags: [] },
        ],
      },
    ],
  },
};
