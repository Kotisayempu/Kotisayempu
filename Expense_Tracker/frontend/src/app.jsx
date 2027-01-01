import React, { useState } from 'react';

const ExpenseTracker = () => {
  const [expenses, setExpenses] = useState([
    { id: 1, description: 'Groceries', amount: 1200 },
    { id: 2, description: 'Internet Bill', amount: 750 },
  ]);

  const [description, setDescription] = useState('');
  const [amount, setAmount] = useState('');

  // --- THE CURRENCY LOGIC ---
  // This function ensures the number is formatted correctly as Indian Rupees
  const formatINR = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 2,
    }).format(amount);
  };

  const addExpense = (e) => {
    e.preventDefault();
    if (!description || !amount) return;

    const newExpense = {
      id: Date.now(),
      description,
      amount: parseFloat(amount),
    };

    setExpenses([...expenses, newExpense]);
    setDescription('');
    setAmount('');
  };

  const totalAmount = expenses.reduce((acc, curr) => acc + curr.amount, 0);

  return (
    <div className="p-8 max-w-md mx-auto bg-white shadow-lg rounded-xl mt-10">
      <h1 className="text-2xl font-bold mb-6 text-gray-800">Expense Tracker (INR)</h1>
      
      {/* Form to add new expense */}
      <form onSubmit={addExpense} className="space-y-4 mb-8">
        <div>
          <label className="block text-sm font-medium text-gray-600">Description</label>
          <input
            type="text"
            className="w-full p-2 border rounded mt-1"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="e.g. Dinner"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-600">Amount (₹)</label>
          <input
            type="number"
            className="w-full p-2 border rounded mt-1"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            placeholder="Enter amount"
          />
        </div>
        <button 
          type="submit" 
          className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 transition"
        >
          Add Expense
        </button>
      </form>

      {/* List of Expenses */}
      <div>
        <h2 className="text-xl font-semibold mb-4">Recent Expenses</h2>
        <ul className="space-y-2">
          {expenses.map((item) => (
            <li key={item.id} className="flex justify-between p-3 bg-gray-50 rounded border">
              <span>{item.description}</span>
              <span className="font-bold text-green-700">
                {formatINR(item.amount)} {/* <--- This is where the INR change happens */}
              </span>
            </li>
          ))}
        </ul>
      </div>

      {/* Total Summary */}
      <div className="mt-8 pt-4 border-t">
        <div className="flex justify-between items-center">
          <span className="text-lg font-bold">Total Spent:</span>
          <span className="text-2xl font-bold text-blue-600">
            {formatINR(totalAmount)}
          </span>
        </div>
      </div>
    </div>
  );
};

export default ExpenseTracker;
