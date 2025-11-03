# Quick Start Guide - VTU Results Fetcher

## 🚀 Quick Setup (Windows)

### Option 1: Automated Setup (Recommended)

1. **Run the setup script:**
   ```cmd
   setup.bat
   ```
   This will install all dependencies for both backend and frontend.

2. **Start the application:**
   ```cmd
   start.bat
   ```
   This will open two terminals:
   - Backend server on `http://localhost:5000`
   - Frontend app on `http://localhost:5173`

3. **Open your browser:**
   Navigate to `http://localhost:5173`

### Option 2: Manual Setup

**Terminal 1 - Backend:**
```cmd
cd C:\VTU
pip install -r requirements.txt
python api.py
```

**Terminal 2 - Frontend:**
```cmd
cd C:\VTU\frontend
npm install
npm run dev
```

Then open `http://localhost:5173` in your browser.

## 📝 First Time Use

1. **Select an exam** from the dropdown list
2. **Enter your USN** in format: `4PA23CS102`
   - First digit: Year (1-4)
   - Next 2 letters: College code (PA, MN, JK, etc.)
   - Next 2 digits: Batch year (23, 24, 25, etc.)
   - Next 2 letters: Branch code (CS, EC, ME, etc.)
   - Last 3 digits: Roll number (001-999)
3. **Click "Fetch Results"**
4. Wait 10-30 seconds for automation to complete
5. **View your results** with detailed analysis!

## ✅ What You'll See

- **SGPA**: Your semester grade point average
- **Total Marks**: Sum of all subject marks
- **Pass/Fail Count**: Number of subjects passed/failed
- **Color-coded marks**: Easy to see performance at a glance
- **Subject-wise details**: Internal, External, Total marks
- **Performance message**: Personalized feedback

## ⚠️ Common Issues

### "Cannot connect to server"
- Make sure backend is running: `python api.py`
- Check if port 5000 is available

### "Failed to install dependencies"
- **Python**: Make sure Python 3.8+ is installed
- **Node.js**: Make sure Node.js 18+ is installed
- Try: `pip install --upgrade pip`

### "Chrome driver error"
- Chrome browser must be installed
- Driver will auto-download on first run

### "Invalid USN"
- Check format: `#@@##@@###`
- All letters must be UPPERCASE
- Must be exactly 10 characters

### "University Seat Number not available"
- USN doesn't exist in VTU database
- Double-check your USN
- Try a different exam if results aren't published

## 💡 Tips

1. **Keep both servers running** while using the app
2. **Don't refresh** during result fetching
3. **Wait patiently** - automation takes time
4. **Check exam dates** - results must be published
5. **Session timeout** - Results page closes after 2-5 minutes (expected)

## 📱 Browser Support

- ✅ Chrome (Recommended)
- ✅ Edge
- ✅ Firefox
- ⚠️ Safari (Limited testing)

## 🔒 Privacy

- Your USN and results are **not stored** anywhere
- All processing happens **locally** on your machine
- No data is sent to external servers (except VTU)

## 📊 Understanding Results

### SGPA Calculation
- Based on VTU grading system
- Uses standard VTU grade points
- Assumes 4 credits per subject (if not specified)

### Grade Points
- S: 10 (Outstanding) - 90-100 marks
- A: 9 (Excellent) - 80-89 marks
- B: 8 (Very Good) - 70-79 marks
- C: 7 (Good) - 60-69 marks
- D: 6 (Average) - 50-59 marks
- E: 5 (Pass) - 40-49 marks
- F: 0 (Fail) - Below 40 marks

### Color Coding
- 🟢 **Green**: 90-100 (Outstanding)
- 🔵 **Blue**: 80-89 (Excellent)
- 🟣 **Purple**: 70-79 (Very Good)
- 🟠 **Amber**: 60-69 (Good)
- 🟠 **Orange**: 50-59 (Average)
- 🟡 **Yellow**: 40-49 (Pass)
- 🔴 **Red**: 0-39 (Fail)

## 🎯 Example USNs

Format: `#@@##@@###`

- `4PA23CS102` - Valid ✅
- `2MN25EC021` - Valid ✅
- `4JK19IC009` - Valid ✅
- `1AB20ME045` - Valid ✅
- `PA23CS102` - Invalid ❌ (Missing year digit)
- `4PA23C5102` - Invalid ❌ (Wrong format)
- `4PA23CS10` - Invalid ❌ (Too short)

## 🆘 Need Help?

1. Read the full [README.md](README.md)
2. Check [Troubleshooting](README.md#-troubleshooting) section
3. Verify all dependencies are installed
4. Make sure both servers are running
5. Check browser console for errors (F12)

## 🎉 Success!

If you see your results with SGPA and analysis:
- 🎯 Everything is working correctly!
- 📊 Share your success with friends
- ⭐ Consider starring the repository
- 💪 Keep up the great work on your studies!

---

**Happy Learning! 📚✨**
