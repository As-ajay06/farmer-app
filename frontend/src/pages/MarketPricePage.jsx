import React, { useState, useEffect } from 'react';
import { marketData } from '../data/mockMarketData';
import { FaArrowUp, FaArrowDown, FaSearch } from 'react-icons/fa';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend
} from 'recharts';

// Custom Tooltip component for multiple lines
const CustomTooltip = ({ active, payload, label, selectedScope }) => {
  if (active && payload && payload.length) {
    const currencySymbol = selectedScope === 'local' ? '₹' : '$';
    return (
      <div className="bg-white/90 p-4 border rounded-lg shadow-md text-sm">
        <p className="font-bold mb-1">{`Date: ${label}`}</p>
        {payload.map((entry, index) => (
          <p key={`item-${index}`} style={{ color: entry.color }}>
            {`${entry.name}: ${currencySymbol}${entry.value}`}
          </p>
        ))}
      </div>
    );
  }
  return null;
};

const MarketPricePage = () => {
  const [selectedScope, setSelectedScope] = useState('local');
  const [selectedCrop, setSelectedCrop] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filteredCrops, setFilteredCrops] = useState([]);
  const [chartType, setChartType] = useState('timeseries');

  const cropsToDisplay = selectedScope === 'local' ? marketData.local : marketData.global;

  useEffect(() => {
    const result = cropsToDisplay.filter(crop =>
      crop.crop.toLowerCase().includes(searchTerm.toLowerCase())
    );
    setFilteredCrops(result);
    if (result.length > 0 && selectedCrop && !result.some(c => c.crop === selectedCrop.crop)) {
        setSelectedCrop(result[0]);
    } else if (result.length > 0 && !selectedCrop) {
        setSelectedCrop(result[0]);
    } else if (result.length === 0) {
        setSelectedCrop(null);
    }
  }, [searchTerm, selectedScope, cropsToDisplay, selectedCrop]);

  const handleCardClick = (crop) => {
    setSelectedCrop(crop);
  };

  const chartData = selectedCrop?.price_history || [];

  return (
    <div className="bg-gray-50 min-h-screen pt-40 px-4"> {/* Added pt-40 to prevent content from being hidden */}
      <div className="container mx-auto p-6 bg-white shadow-lg rounded-lg">
        <h1 className="text-3xl font-bold text-gray-800 text-center mb-6">
          Market Price Analysis
        </h1>

        <div className="flex justify-center space-x-4 mb-8">
          <button
            onClick={() => { setSelectedScope('local'); setSelectedCrop(null); }}
            className={`px-6 py-2 rounded-full font-semibold transition ${selectedScope === 'local' ? 'bg-green-700 text-white' : 'bg-gray-200 text-gray-700'}`}
          >
            Local Crops
          </button>
          <button
            onClick={() => { setSelectedScope('global'); setSelectedCrop(null); }}
            className={`px-6 py-2 rounded-full font-semibold transition ${selectedScope === 'global' ? 'bg-green-700 text-white' : 'bg-gray-200 text-gray-700'}`}
          >
            Global Crops
          </button>
        </div>

        {/* Search Bar */}
        <div className="flex justify-center mb-8">
          <div className="relative w-full max-w-md">
            <input
              type="text"
              placeholder="Search for a crop..."
              className="w-full px-4 py-2 pl-10 border rounded-full focus:outline-none focus:ring-2 focus:ring-green-500"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            <FaSearch className="absolute top-1/2 left-3 transform -translate-y-1/2 text-gray-400" />
          </div>
        </div>

        {/* Crop Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          {filteredCrops.length > 0 ? (
            filteredCrops.map((crop, index) => (
              <div
                key={index}
                onClick={() => handleCardClick(crop)}
                className={`bg-green-50 rounded-lg p-6 shadow-md cursor-pointer hover:shadow-lg transition-shadow duration-300 ${selectedCrop === crop ? 'ring-2 ring-green-700' : ''}`}
              >
                <h2 className="text-xl font-bold text-gray-800 mb-2">{crop.crop}</h2>
                <p className="text-sm text-gray-600 mb-4">Location: {crop.location}</p>
                <div className="flex items-center space-x-2 text-3xl font-bold mb-2">
                  <span className={crop.trend === 'increasing' ? 'text-green-500' : 'text-red-500'}>
                    {crop.trend === 'increasing' ? <FaArrowUp /> : <FaArrowDown />}
                  </span>
                  <span className="text-gray-800">
                    {crop.currentPrice.avg}{selectedScope === 'local' ? '₹' : '$'}
                  </span>
                </div>
                <p className="text-gray-600">Current Average Price</p>
              </div>
            ))
          ) : (
            <div className="col-span-full text-center text-gray-500">No crops found.</div>
          )}
        </div>

        {/* Full Report View */}
        {selectedCrop && (
          <div className="bg-gray-100 rounded-lg p-6">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">{selectedCrop.crop} Report ({selectedCrop.location})</h2>
            
            <div className="mb-6">
              <h3 className="text-lg font-bold text-gray-700 mb-2">Key Price Metrics</h3>
              <p className="text-gray-600">
                <strong>Average:</strong> {selectedCrop.currentPrice.avg}{selectedScope === 'local' ? '₹' : '$'} | 
                <strong>Low:</strong> {selectedCrop.currentPrice.low}{selectedScope === 'local' ? '₹' : '$'} | 
                <strong>High:</strong> {selectedCrop.currentPrice.high}{selectedScope === 'local' ? '₹' : '$'}
              </p>
            </div>

            {selectedCrop.price_history && selectedCrop.price_history.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-bold text-gray-700 mb-4">Price History (Monthly)</h3>
                <div className="flex justify-end space-x-2 mb-4">
                    <button
                        onClick={() => setChartType('timeseries')}
                        className={`px-4 py-1 rounded-full text-sm ${chartType === 'timeseries' ? 'bg-green-700 text-white' : 'bg-gray-200 text-gray-700'}`}
                    >
                        Timeseries
                    </button>
                </div>


                {chartType === 'timeseries' && (
                    <ResponsiveContainer width="100%" height={300}>
                      <LineChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="date" />
                        <YAxis />
                        <Tooltip content={<CustomTooltip selectedScope={selectedScope} />} />
                        <Legend />
                        <Line type="monotone" dataKey="min_price" stroke="#8884d8" name="Min Price" />
                        <Line type="monotone" dataKey="modal_price" stroke="#82ca9d" name="Modal Price" />
                        <Line type="monotone" dataKey="max_price" stroke="#ffc658" name="Max Price" />
                      </LineChart>
                    </ResponsiveContainer>
                )}
              </div>
            )}

            <div className="mb-6">
              <h3 className="text-lg font-bold text-gray-700 mb-2">Factors Affecting Prices</h3>
              <ul className="list-disc list-inside text-gray-600 space-y-1">
                {selectedCrop.factors.map((factor, index) => (
                  <li key={index}>{factor}</li>
                ))}
              </ul>
            </div>
            
            <div className="mb-6">
              <h3 className="text-lg font-bold text-gray-700 mb-2">Predictions</h3>
              <p className="text-gray-600">{selectedCrop.predictions}</p>
            </div>
            
            <div className="bg-green-50 p-4 rounded-lg border-l-4 border-green-700">
              <h3 className="text-lg font-bold text-green-700 mb-2">Recommendations</h3>
              <p className="text-gray-800">{selectedCrop.recommendations}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default MarketPricePage;