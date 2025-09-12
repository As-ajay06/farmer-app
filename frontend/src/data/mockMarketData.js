// src/data/mockMarketData.js

export const marketData = {
  local: [
    {
      location: "Ludhiana, Punjab",
      crop: "Wheat",
      currentPrice: { avg: 2480, low: 2400, high: 2550 },
      trend: "increasing",
      factors: [
        "Strong demand from government procurement",
        "Limited local supplies due to recent rains",
        "Higher global commodity prices"
      ],
      predictions: "Prices are expected to continue increasing in the short term, with a potential peak in the coming weeks.",
      recommendations: "Farmers are advised to monitor government announcements and consider selling at the current market price to take advantage of the high demand.",
      price_history: [
        { date: 'Sep, 2024', min_price: 2500, modal_price: 2600, max_price: 2650 },
        { date: 'Oct, 2024', min_price: 2600, modal_price: 2700, max_price: 2750 },
        { date: 'Nov, 2024', min_price: 2670, modal_price: 2800, max_price: 2900 },
        { date: 'Dec, 2024', min_price: 2680, modal_price: 2800, max_price: 2900 },
        { date: 'Jan, 2025', min_price: 2780, modal_price: 2900, max_price: 3000 },
        { date: 'Feb, 2025', min_price: 2700, modal_price: 2880, max_price: 2950 },
        { date: 'Mar, 2025', min_price: 2550, modal_price: 2720, max_price: 2800 },
        { date: 'Apr, 2025', min_price: 2400, modal_price: 2480, max_price: 2700 },
        { date: 'May, 2025', min_price: 2420, modal_price: 2500, max_price: 2600 },
        { date: 'Jun, 2025', min_price: 2450, modal_price: 2520, max_price: 2620 },
        { date: 'Jul, 2025', min_price: 2480, modal_price: 2550, max_price: 2650 },
        { date: 'Aug, 2025', min_price: 2520, modal_price: 2580, max_price: 2680 },
        { date: 'Sep, 2025', min_price: 2550, modal_price: 2600, max_price: 2700 },
      ]
    },
    // ... other local crops (update their price_history similarly)
    {
      location: "Ludhiana, Punjab",
      crop: "Basmati Rice",
      currentPrice: { avg: 3120, low: 3000, high: 3250 },
      trend: "increasing",
      factors: [
        "High export demand from Middle East",
        "Favorable government policies on export",
        "Good quality yield this season"
      ],
      predictions: "Prices are expected to rise as international demand increases for the new harvest.",
      recommendations: "Consider holding a portion of the crop to sell at a later date for a higher price.",
      price_history: [
        { date: 'Sep, 2024', min_price: 2900, modal_price: 3000, max_price: 3100 },
        { date: 'Oct, 2024', min_price: 2950, modal_price: 3050, max_price: 3150 },
        { date: 'Nov, 2024', min_price: 3000, modal_price: 3100, max_price: 3200 },
        { date: 'Dec, 2024', min_price: 3050, modal_price: 3150, max_price: 3250 },
        { date: 'Jan, 2025', min_price: 3100, modal_price: 3200, max_price: 3300 },
        { date: 'Feb, 2025', min_price: 3080, modal_price: 3180, max_price: 3280 },
        { date: 'Mar, 2025', min_price: 3050, modal_price: 3150, max_price: 3250 },
        { date: 'Apr, 2025', min_price: 3000, modal_price: 3100, max_price: 3200 },
        { date: 'May, 2025', min_price: 3020, modal_price: 3120, max_price: 3220 },
        { date: 'Jun, 2025', min_price: 3050, modal_price: 3150, max_price: 3250 },
        { date: 'Jul, 2025', min_price: 3080, modal_price: 3180, max_price: 3280 },
        { date: 'Aug, 2025', min_price: 3100, modal_price: 3200, max_price: 3300 },
        { date: 'Sep, 2025', min_price: 3120, modal_price: 3220, max_price: 3320 },
      ]
    },
    {
      location: "Bhatinda, Punjab",
      crop: "Cotton",
      currentPrice: { avg: 6200, low: 6100, high: 6300 },
      trend: "decreasing",
      factors: [
        "Increased supplies from neighboring states",
        "Weaker demand from local textile industries"
      ],
      predictions: "Prices may remain low in the short term until industrial demand picks up.",
      recommendations: "Sell smaller lots at regular intervals to minimize risk from price fluctuations.",
      price_history: [
        { date: 'Sep, 2024', min_price: 6400, modal_price: 6500, max_price: 6600 },
        { date: 'Oct, 2024', min_price: 6350, modal_price: 6450, max_price: 6550 },
        { date: 'Nov, 2024', min_price: 6300, modal_price: 6400, max_price: 6500 },
        { date: 'Dec, 2024', min_price: 6250, modal_price: 6350, max_price: 6450 },
        { date: 'Jan, 2025', min_price: 6200, modal_price: 6300, max_price: 6400 },
        { date: 'Feb, 2025', min_price: 6150, modal_price: 6250, max_price: 6350 },
        { date: 'Mar, 2025', min_price: 6100, modal_price: 6200, max_price: 6300 },
        { date: 'Apr, 2025', min_price: 6050, modal_price: 6150, max_price: 6250 },
        { date: 'May, 2025', min_price: 6100, modal_price: 6200, max_price: 6300 },
        { date: 'Jun, 2025', min_price: 6150, modal_price: 6250, max_price: 6350 },
        { date: 'Jul, 2025', min_price: 6200, modal_price: 6300, max_price: 6400 },
        { date: 'Aug, 2025', min_price: 6250, modal_price: 6350, max_price: 6450 },
        { date: 'Sep, 2025', min_price: 6200, modal_price: 6300, max_price: 6400 },
      ]
    }
  ],
  global: [
    {
      location: "Global",
      crop: "Rice",
      currentPrice: { avg: 13.50, low: 12.80, high: 14.20 },
      trend: "decreasing",
      factors: [
        "Increased global supply after export bans were lifted",
        "Weaker international demand"
      ],
      predictions: "Prices are likely to continue a downward trend in the short term.",
      recommendations: "Monitor the market closely and consider selling at the current price to avoid further losses.",
      price_history: [
        { date: 'Sep, 2024', min_price: 13.00, modal_price: 13.80, max_price: 14.50 },
        { date: 'Oct, 2024', min_price: 12.80, modal_price: 13.60, max_price: 14.30 },
        { date: 'Nov, 2024', min_price: 12.60, modal_price: 13.40, max_price: 14.10 },
        { date: 'Dec, 2024', min_price: 12.50, modal_price: 13.30, max_price: 14.00 },
        { date: 'Jan, 2025', min_price: 12.40, modal_price: 13.20, max_price: 13.90 },
        { date: 'Feb, 2025', min_price: 12.30, modal_price: 13.10, max_price: 13.80 },
        { date: 'Mar, 2025', min_price: 12.20, modal_price: 13.00, max_price: 13.70 },
        { date: 'Apr, 2025', min_price: 12.10, modal_price: 12.90, max_price: 13.60 },
        { date: 'May, 2025', min_price: 12.00, modal_price: 12.80, max_price: 13.50 },
        { date: 'Jun, 2025', min_price: 11.90, modal_price: 12.70, max_price: 13.40 },
        { date: 'Jul, 2025', min_price: 11.80, modal_price: 12.60, max_price: 13.30 },
        { date: 'Aug, 2025', min_price: 11.70, modal_price: 12.50, max_price: 13.20 },
        { date: 'Sep, 2025', min_price: 11.60, modal_price: 12.40, max_price: 13.10 },
      ]
    },
    {
      location: "Global",
      crop: "Corn",
      currentPrice: { avg: 6.85, low: 6.50, high: 7.10 },
      trend: "decreasing",
      factors: [
        "High U.S. inventory levels",
        "Reduced demand from feed industry and biofuel sector"
      ],
      predictions: "Prices are expected to remain stable or decline slightly in the near term.",
      recommendations: "Hold off on selling and monitor inventory reports for a potential rebound in prices.",
      price_history: [
        { date: 'Sep, 2024', min_price: 6.80, modal_price: 7.00, max_price: 7.20 },
        { date: 'Oct, 2024', min_price: 6.70, modal_price: 6.90, max_price: 7.10 },
        { date: 'Nov, 2024', min_price: 6.60, modal_price: 6.80, max_price: 7.00 },
        { date: 'Dec, 2024', min_price: 6.50, modal_price: 6.70, max_price: 6.90 },
        { date: 'Jan, 2025', min_price: 6.40, modal_price: 6.60, max_price: 6.80 },
        { date: 'Feb, 2025', min_price: 6.30, modal_price: 6.50, max_price: 6.70 },
        { date: 'Mar, 2025', min_price: 6.20, modal_price: 6.40, max_price: 6.60 },
        { date: 'Apr, 2025', min_price: 6.10, modal_price: 6.30, max_price: 6.50 },
        { date: 'May, 2025', min_price: 6.00, modal_price: 6.20, max_price: 6.40 },
        { date: 'Jun, 2025', min_price: 5.90, modal_price: 6.10, max_price: 6.30 },
        { date: 'Jul, 2025', min_price: 5.80, modal_price: 6.00, max_price: 6.20 },
        { date: 'Aug, 2025', min_price: 5.70, modal_price: 5.90, max_price: 6.10 },
        { date: 'Sep, 2025', min_price: 5.60, modal_price: 5.80, max_price: 6.00 },
      ]
    },
    {
      location: "Global",
      crop: "Soybeans",
      currentPrice: { avg: 14.20, low: 13.90, high: 14.50 },
      trend: "increasing",
      factors: [
        "Strong export demand from China",
        "Dry weather concerns in South America"
      ],
      predictions: "Prices are expected to increase in the short term due to supply concerns.",
      recommendations: "Sell at the current market price to take advantage of the high demand."
      ,
      price_history: [
        { date: 'Sep, 2024', min_price: 13.00, modal_price: 13.50, max_price: 14.00 },
        { date: 'Oct, 2024', min_price: 13.20, modal_price: 13.70, max_price: 14.20 },
        { date: 'Nov, 2024', min_price: 13.40, modal_price: 13.90, max_price: 14.40 },
        { date: 'Dec, 2024', min_price: 13.60, modal_price: 14.10, max_price: 14.60 },
        { date: 'Jan, 2025', min_price: 13.80, modal_price: 14.30, max_price: 14.80 },
        { date: 'Feb, 2025', min_price: 14.00, modal_price: 14.50, max_price: 15.00 },
        { date: 'Mar, 2025', min_price: 14.20, modal_price: 14.70, max_price: 15.20 },
        { date: 'Apr, 2025', min_price: 14.00, modal_price: 14.50, max_price: 15.00 },
        { date: 'May, 2025', min_price: 14.10, modal_price: 14.60, max_price: 15.10 },
        { date: 'Jun, 2025', min_price: 14.20, modal_price: 14.70, max_price: 15.20 },
        { date: 'Jul, 2025', min_price: 14.30, modal_price: 14.80, max_price: 15.30 },
        { date: 'Aug, 2025', min_price: 14.40, modal_price: 14.90, max_price: 15.40 },
        { date: 'Sep, 2025', min_price: 14.50, modal_price: 15.00, max_price: 15.50 },
      ]
    }
  ]
};