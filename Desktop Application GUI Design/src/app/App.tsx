import { useState } from 'react';
import { Copy, Save, Moon, Sun } from 'lucide-react';

export default function App() {
  const [isDark, setIsDark] = useState(false);

  const toggleTheme = () => {
    setIsDark(!isDark);
    document.documentElement.classList.toggle('dark');
  };

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text);
  };

  return (
    <div className={`min-h-screen w-full bg-background text-foreground ${isDark ? 'dark' : ''}`}>
      {/* Header with theme toggle */}
      <div className="sticky top-0 z-10 bg-primary text-primary-foreground px-6 py-4 flex items-center justify-between shadow-md">
        <h1 className="text-xl">Assistant with a protocol</h1>
        <button
          onClick={toggleTheme}
          className="p-2 rounded-lg hover:bg-primary-foreground/10 transition-colors"
          aria-label="Toggle theme"
        >
          {isDark ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
        </button>
      </div>

      {/* Main content - scrollable */}
      <div className="overflow-y-auto pb-8">
        {/* Block 1: Meteorological conditions */}
        <div className="px-6 py-6 border-b border-border">
          <h2 className="mb-4">Meteorological conditions</h2>

          <div className="flex items-center gap-3 mb-3">
            <label className="w-24">Temperature</label>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <span className="text-muted-foreground">-</span>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>

          <div className="flex items-center gap-3 mb-3">
            <label className="w-24">Pressure</label>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <span className="text-muted-foreground">-</span>
            <input
              type="text"
              maxLength={5}
              className="w-24 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>

          <div className="flex items-center gap-3">
            <label className="w-24">Humidity</label>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <span className="text-muted-foreground">-</span>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>
        </div>

        {/* Block 2: Indoor conditions */}
        <div className="px-6 py-6 border-b border-border">
          <h2 className="mb-4">Indoor conditions</h2>

          <div className="flex items-center gap-3 mb-3">
            <label className="w-24">Temperature</label>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <span className="text-muted-foreground">-</span>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>

          <div className="flex items-center gap-3 mb-3">
            <label className="w-24">Pressure</label>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <span className="text-muted-foreground">-</span>
            <input
              type="text"
              maxLength={5}
              className="w-24 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>

          <div className="flex items-center gap-3">
            <label className="w-24">Humidity</label>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <span className="text-muted-foreground">-</span>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>
        </div>

        {/* Block 3: Measurement point */}
        <div className="px-6 py-6 border-b border-border">
          <h2 className="mb-4">Measurement point</h2>

          <div className="mb-3">
            <label className="block mb-2">Reference point</label>
          </div>

          <div className="flex items-center gap-3 mb-3">
            <input
              type="text"
              maxLength={32}
              className="flex-1 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <button className="p-2 bg-primary text-primary-foreground rounded-lg hover:opacity-90 transition-opacity">
              <Save className="w-5 h-5" />
            </button>
          </div>

          <div className="flex items-center gap-3 mb-3">
            <label className="w-20">Distance</label>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <label className="w-20">Azimuth</label>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>

          <div className="mb-3">
            <label className="block mb-2">Address</label>
            <input
              type="text"
              maxLength={48}
              className="w-full px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>

          <div className="flex items-center gap-6 mb-3">
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="radio" name="location-type" className="w-4 h-4 text-primary" defaultChecked />
              <span>street</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="radio" name="location-type" className="w-4 h-4 text-primary" />
              <span>room</span>
            </label>
          </div>

          <div className="flex items-center gap-6 mb-4">
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="radio" name="address-type" className="w-4 h-4 text-primary" defaultChecked />
              <span>with address</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="radio" name="address-type" className="w-4 h-4 text-primary" />
              <span>without address</span>
            </label>
          </div>

          <button className="w-full py-3 mb-3 bg-primary text-primary-foreground rounded-lg hover:opacity-90 transition-opacity">
            Form point description
          </button>

          <div className="flex items-center gap-3">
            <input
              type="text"
              maxLength={256}
              className="flex-1 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <button
              onClick={() => handleCopy('')}
              className="p-2 bg-secondary text-secondary-foreground rounded-lg hover:opacity-90 transition-opacity"
            >
              <Copy className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Block 4: Measured values */}
        <div className="px-6 py-6">
          <h2 className="mb-4">Measured values</h2>

          <div className="flex items-center gap-3 mb-4">
            <label className="w-32">PPE/Tension</label>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <span className="text-muted-foreground">-</span>
            <input
              type="text"
              maxLength={4}
              className="w-20 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>

          <button className="w-full py-3 mb-4 bg-primary text-primary-foreground rounded-lg hover:opacity-90 transition-opacity">
            Calculate
          </button>

          <div className="flex items-center gap-3 mb-3">
            <label className="w-40">Measured values</label>
            <input
              type="text"
              maxLength={24}
              className="flex-1 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <button
              onClick={() => handleCopy('')}
              className="p-2 bg-secondary text-secondary-foreground rounded-lg hover:opacity-90 transition-opacity"
            >
              <Copy className="w-5 h-5" />
            </button>
          </div>

          <div className="flex items-center gap-3 mb-3">
            <label className="w-40">Result</label>
            <input
              type="text"
              maxLength={8}
              className="w-32 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <button
              onClick={() => handleCopy('')}
              className="p-2 bg-secondary text-secondary-foreground rounded-lg hover:opacity-90 transition-opacity"
            >
              <Copy className="w-5 h-5" />
            </button>
          </div>

          <div className="flex items-center gap-3 mb-4">
            <label className="w-40">Uncertainty</label>
            <input
              type="text"
              maxLength={8}
              className="w-32 px-3 py-2 bg-input-background rounded-lg border border-border focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <button
              onClick={() => handleCopy('')}
              className="p-2 bg-secondary text-secondary-foreground rounded-lg hover:opacity-90 transition-opacity"
            >
              <Copy className="w-5 h-5" />
            </button>
          </div>

          <button className="w-full py-3 bg-accent text-accent-foreground rounded-lg hover:opacity-90 transition-opacity">
            Copy everything
          </button>
        </div>
      </div>
    </div>
  );
}