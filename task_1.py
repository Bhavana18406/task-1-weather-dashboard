# task1_weather_plots.py
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import pandas as pd
from datetime import datetime
import json
import numpy as np

class WeatherDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Dashboard with Plots - Task 1")
        self.root.geometry("1400x900")
        
        # API Configuration
        self.API_KEY = "your_API_KEY"  # Replace with your actual API key
        self.BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
        self.FORECAST_URL = "http://api.openweathermap.org/data/2.5/forecast"
        
        # Data storage
        self.weather_data = None
        self.forecast_data = None
        
        # Create GUI
        self.setup_gui()
        
        # Set default city
        self.fetch_weather("London")
    
    def setup_gui(self):
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tab 1: Search and Current Weather
        self.tab1 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab1, text="🔍 Search & Current Weather")
        
        # Tab 2: Plot Visualizations
        self.tab2 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab2, text="📊 Plot Diagrams")
        
        # Tab 3: Forecast Data
        self.tab3 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab3, text="📈 Forecast Analysis")
        
        # Setup each tab
        self.setup_tab1()
        self.setup_tab2()
        self.setup_tab3()
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = tk.Label(self.root, textvariable=self.status_var, 
                             bd=1, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def setup_tab1(self):
        # Search Frame
        search_frame = ttk.LabelFrame(self.tab1, text="City Search", padding=10)
        search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # City Entry
        ttk.Label(search_frame, text="Enter City:").grid(row=0, column=0, padx=5, pady=5)
        self.city_var = tk.StringVar(value="London")
        city_entry = ttk.Entry(search_frame, textvariable=self.city_var, width=30)
        city_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Country Entry (optional)
        ttk.Label(search_frame, text="Country (optional):").grid(row=0, column=2, padx=5, pady=5)
        self.country_var = tk.StringVar()
        country_entry = ttk.Entry(search_frame, textvariable=self.country_var, width=20)
        country_entry.grid(row=0, column=3, padx=5, pady=5)
        
        # Fetch Button
        fetch_btn = ttk.Button(search_frame, text="Fetch Weather", 
                              command=self.on_fetch_clicked)
        fetch_btn.grid(row=0, column=4, padx=10, pady=5)
        
        # Quick Cities Buttons
        quick_frame = ttk.Frame(search_frame)
        quick_frame.grid(row=1, column=0, columnspan=5, pady=10)
        
        ttk.Label(quick_frame, text="Quick Cities:").pack(side=tk.LEFT, padx=5)
        
        cities = ["London", "New York", "Tokyo", "Paris", "Delhi", "Sydney"]
        for city in cities:
            btn = ttk.Button(quick_frame, text=city, 
                           command=lambda c=city: self.quick_city(c),
                           width=10)
            btn.pack(side=tk.LEFT, padx=2)
        
        # Current Weather Display
        weather_frame = ttk.LabelFrame(self.tab1, text="Current Weather", padding=10)
        weather_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Weather Info Text
        self.weather_text = scrolledtext.ScrolledText(weather_frame, 
                                                     height=15,
                                                     font=('Consolas', 10))
        self.weather_text.pack(fill=tk.BOTH, expand=True)
        
        # Action Buttons
        btn_frame = ttk.Frame(self.tab1)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        buttons = [
            ("Show Plots", self.show_plots_tab, 0),
            ("Show Forecast", self.show_forecast_tab, 1),
            ("Save to CSV", self.save_to_csv, 2),
            ("Export Report", self.export_report, 3),
            ("Clear Data", self.clear_data, 4)
        ]
        
        for text, command, col in buttons:
            btn = ttk.Button(btn_frame, text=text, command=command)
            btn.grid(row=0, column=col, padx=5, pady=5, sticky='ew')
            btn_frame.columnconfigure(col, weight=1)
    
    def setup_tab2(self):
        # Create matplotlib figure with subplots
        self.fig = Figure(figsize=(12, 8), dpi=100)
        
        # Create subplot positions
        self.ax1 = self.fig.add_subplot(221)  # Temperature Trend
        self.ax2 = self.fig.add_subplot(222)  # Weather Parameters
        self.ax3 = self.fig.add_subplot(223)  # Wind Analysis
        self.ax4 = self.fig.add_subplot(224)  # Humidity/Pressure
        
        # Create canvas
        self.canvas = FigureCanvasTkAgg(self.fig, self.tab2)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Add toolbar
        toolbar = NavigationToolbar2Tk(self.canvas, self.tab2)
        toolbar.update()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Plot controls
        controls_frame = ttk.Frame(self.tab2)
        controls_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(controls_frame, text="Plot Style:").pack(side=tk.LEFT, padx=5)
        
        self.plot_style = tk.StringVar(value="bar")
        styles = ["bar", "line", "scatter", "area"]
        for style in styles:
            rb = ttk.Radiobutton(controls_frame, text=style.capitalize(),
                                variable=self.plot_style, value=style,
                                command=self.update_plots)
            rb.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(controls_frame, text="Refresh Plots", 
                  command=self.update_plots).pack(side=tk.RIGHT, padx=5)
        ttk.Button(controls_frame, text="Save Plot", 
                  command=self.save_plot).pack(side=tk.RIGHT, padx=5)
    
    def setup_tab3(self):
        # Forecast display area
        forecast_frame = ttk.LabelFrame(self.tab3, text="5-Day Forecast", padding=10)
        forecast_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.forecast_text = scrolledtext.ScrolledText(forecast_frame,
                                                      height=20,
                                                      font=('Consolas', 10))
        self.forecast_text.pack(fill=tk.BOTH, expand=True)
        
        # Forecast plot frame
        plot_frame = ttk.LabelFrame(self.tab3, text="Forecast Trends", padding=10)
        plot_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.forecast_fig = Figure(figsize=(10, 6), dpi=100)
        self.forecast_ax = self.forecast_fig.add_subplot(111)
        
        self.forecast_canvas = FigureCanvasTkAgg(self.forecast_fig, plot_frame)
        self.forecast_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def quick_city(self, city):
        self.city_var.set(city)
        self.on_fetch_clicked()
    
    def on_fetch_clicked(self):
        city = self.city_var.get().strip()
        country = self.country_var.get().strip()
        
        if not city:
            messagebox.showwarning("Input Error", "Please enter a city name!")
            return
        
        if country:
            query = f"{city},{country}"
        else:
            query = city
        
        self.status_var.set(f"Fetching weather data for {query}...")
        self.root.update()
        
        self.fetch_weather(query)
    
    def fetch_weather(self, query):
        try:
            # Fetch current weather
            params = {'q': query, 'appid': self.API_KEY, 'units': 'metric'}
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            
            if response.status_code == 200:
                self.weather_data = response.json()
                self.display_current_weather()
                self.update_plots()
                self.fetch_forecast(query)
                self.status_var.set(f"Weather data fetched for {query}")
                self.notebook.select(1)  # Switch to plots tab
            else:
                messagebox.showerror("API Error", 
                                   f"Error: {self.weather_data.get('message', 'Unknown error')}")
                self.status_var.set("Failed to fetch data")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch weather data: {str(e)}")
            self.status_var.set("Error occurred")
    
    def fetch_forecast(self, query):
        try:
            params = {'q': query, 'appid': self.API_KEY, 'units': 'metric'}
            response = requests.get(self.FORECAST_URL, params=params, timeout=10)
            
            if response.status_code == 200:
                self.forecast_data = response.json()
                self.display_forecast()
            else:
                self.forecast_data = None
        
        except Exception as e:
            self.forecast_data = None
    
    def display_current_weather(self):
        if not self.weather_data:
            return
        
        data = self.weather_data
        main = data['main']
        weather = data['weather'][0]
        wind = data['wind']
        
        report = f"""
{'='*60}
CURRENT WEATHER REPORT
{'='*60}
Location:       {data['name']}, {data['sys']['country']}
Coordinates:    Lat: {data['coord']['lat']}, Lon: {data['coord']['lon']}
Local Time:     {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Timezone:       UTC{data['timezone']//3600:+d}

{'='*60}
WEATHER CONDITIONS
{'='*60}
Temperature:    {main['temp']}°C
Feels Like:     {main['feels_like']}°C
Min Temp:       {main['temp_min']}°C
Max Temp:       {main['temp_max']}°C
Pressure:       {main['pressure']} hPa
Humidity:       {main['humidity']}%
Sea Level:      {main.get('sea_level', 'N/A')} hPa
Ground Level:   {main.get('grnd_level', 'N/A')} hPa

Wind Speed:     {wind['speed']} m/s
Wind Direction: {wind.get('deg', 'N/A')}°
Gust:           {wind.get('gust', 'N/A')} m/s

Cloud Cover:    {data['clouds']['all']}%
Visibility:     {data.get('visibility', 'N/A')} meters

Sunrise:        {datetime.fromtimestamp(data['sys']['sunrise']).strftime('%H:%M:%S')}
Sunset:         {datetime.fromtimestamp(data['sys']['sunset']).strftime('%H:%M:%S')}

Weather:        {weather['main']} - {weather['description'].title()}
{'='*60}
        """
        
        self.weather_text.delete(1.0, tk.END)
        self.weather_text.insert(1.0, report)
    
    def update_plots(self):
        if not self.weather_data:
            return
        
        # Clear all axes
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
        
        data = self.weather_data
        main = data['main']
        wind = data['wind']
        
        # Plot 1: Temperature Comparison
        temps = [main['temp'], main['feels_like'], main['temp_min'], main['temp_max']]
        temp_labels = ['Current', 'Feels Like', 'Min', 'Max']
        
        if self.plot_style.get() == "bar":
            bars1 = self.ax1.bar(temp_labels, temps, color=['#FF6B6B', '#FF8E53', '#4ECDC4', '#45B7D1'])
            self.ax1.bar_label(bars1, padding=3, fmt='%.1f°C')
        elif self.plot_style.get() == "line":
            self.ax1.plot(temp_labels, temps, marker='o', linewidth=2, color='#FF6B6B')
            for i, (x, y) in enumerate(zip(temp_labels, temps)):
                self.ax1.text(x, y + 0.5, f'{y:.1f}°C', ha='center')
        elif self.plot_style.get() == "scatter":
            self.ax1.scatter(temp_labels, temps, s=100, color='#FF6B6B')
            for i, (x, y) in enumerate(zip(temp_labels, temps)):
                self.ax1.text(x, y + 0.5, f'{y:.1f}°C', ha='center')
        
        self.ax1.set_title('Temperature Analysis', fontweight='bold')
        self.ax1.set_ylabel('Temperature (°C)')
        self.ax1.grid(True, alpha=0.3)
        
        # Plot 2: Weather Parameters
        params = ['Humidity', 'Pressure', 'Clouds', 'Visibility']
        values = [
            main['humidity'],
            main['pressure'],
            data['clouds']['all'],
            data.get('visibility', 0) / 1000 if data.get('visibility') else 0
        ]
        units = ['%', 'hPa', '%', 'km']
        
        x_pos = np.arange(len(params))
        
        if self.plot_style.get() == "bar":
            bars2 = self.ax2.bar(x_pos, values, color=['#4ECDC4', '#45B7D1', '#96CEB4', '#FFE66D'])
            self.ax2.bar_label(bars2, padding=3, labels=[f'{v}{u}' for v, u in zip(values, units)])
        else:
            if self.plot_style.get() == "line":
                self.ax2.plot(x_pos, values, marker='s', linewidth=2, color='#4ECDC4')
            elif self.plot_style.get() == "scatter":
                self.ax2.scatter(x_pos, values, s=100, color='#4ECDC4')
            elif self.plot_style.get() == "area":
                self.ax2.fill_between(x_pos, 0, values, alpha=0.5, color='#4ECDC4')
            
            for i, (v, u) in enumerate(zip(values, units)):
                self.ax2.text(i, v + (max(values)*0.02), f'{v}{u}', ha='center')
        
        self.ax2.set_title('Weather Parameters', fontweight='bold')
        self.ax2.set_xticks(x_pos)
        self.ax2.set_xticklabels(params)
        self.ax2.grid(True, alpha=0.3)
        
        # Plot 3: Wind Analysis
        wind_data = {
            'Speed': wind['speed'],
            'Gust': wind.get('gust', 0),
            'Direction': wind.get('deg', 0) / 3.6  # Convert degrees to 0-100 scale
        }
        
        colors = ['#FFD166', '#06D6A0', '#118AB2']
        
        if self.plot_style.get() == "bar":
            bars3 = self.ax3.bar(wind_data.keys(), wind_data.values(), color=colors)
            self.ax3.bar_label(bars3, padding=3, fmt='%.1f')
        else:
            if self.plot_style.get() == "line":
                self.ax3.plot(list(wind_data.keys()), list(wind_data.values()), 
                            marker='^', linewidth=2, color='#118AB2')
            elif self.plot_style.get() == "scatter":
                self.ax3.scatter(list(wind_data.keys()), list(wind_data.values()), 
                               s=100, color='#118AB2')
            
            for i, (k, v) in enumerate(wind_data.items()):
                self.ax3.text(k, v + (max(wind_data.values())*0.02), f'{v:.1f}', ha='center')
        
        self.ax3.set_title('Wind Analysis', fontweight='bold')
        self.ax3.set_ylabel('Value')
        self.ax3.grid(True, alpha=0.3)
        
        # Plot 4: Humidity vs Pressure (Scatter-like)
        metrics = ['Humidity', 'Pressure', 'Temp Range']
        metric_values = [
            main['humidity'],
            main['pressure'],
            main['temp_max'] - main['temp_min']
        ]
        
        # Create bubble chart
        if self.plot_style.get() == "scatter":
            sizes = [v * 10 for v in metric_values]
            scatter = self.ax4.scatter(range(len(metrics)), metric_values, 
                                      s=sizes, alpha=0.6, c=['#EF476F', '#26547C', '#FFD166'])
            
            for i, (metric, value, size) in enumerate(zip(metrics, metric_values, sizes)):
                self.ax4.text(i, value, f'{metric}\n{value:.1f}', 
                            ha='center', va='center', fontsize=9)
        else:
            # Bar chart for other styles
            x_pos = np.arange(len(metrics))
            if self.plot_style.get() == "bar":
                bars4 = self.ax4.bar(x_pos, metric_values, color=['#EF476F', '#26547C', '#FFD166'])
                self.ax4.bar_label(bars4, padding=3, fmt='%.1f')
            elif self.plot_style.get() == "line":
                self.ax4.plot(x_pos, metric_values, marker='D', linewidth=2, color='#EF476F')
                for i, (x, y) in enumerate(zip(x_pos, metric_values)):
                    self.ax4.text(x, y + (max(metric_values)*0.02), f'{y:.1f}', ha='center')
            elif self.plot_style.get() == "area":
                self.ax4.fill_between(x_pos, 0, metric_values, alpha=0.5, color='#EF476F')
                for i, (x, y) in enumerate(zip(x_pos, metric_values)):
                    self.ax4.text(x, y/2, f'{y:.1f}', ha='center', va='center', color='white')
            
            self.ax4.set_xticks(x_pos)
            self.ax4.set_xticklabels(metrics)
        
        self.ax4.set_title('Key Metrics', fontweight='bold')
        self.ax4.grid(True, alpha=0.3)
        
        # Adjust layout and refresh
        self.fig.suptitle(f"Weather Analysis - {self.weather_data['name']}, {self.weather_data['sys']['country']}", 
                         fontsize=14, fontweight='bold')
        self.fig.tight_layout()
        self.canvas.draw()
    
    def show_plots_tab(self):
        self.notebook.select(1)  # Switch to plots tab
    
    def show_forecast_tab(self):
        self.notebook.select(2)  # Switch to forecast tab
    
    def display_forecast(self):
        if not self.forecast_data:
            self.forecast_text.delete(1.0, tk.END)
            self.forecast_text.insert(1.0, "No forecast data available.")
            return
        
        # Clear forecast plot
        self.forecast_ax.clear()
        
        forecast_report = f"""
{'='*70}
5-DAY WEATHER FORECAST - {self.weather_data['name']}, {self.weather_data['sys']['country']}
{'='*70}
Forecast Interval: 3 hours (Total: {len(self.forecast_data['list'])} periods)
City: {self.forecast_data['city']['name']}, {self.forecast_data['city']['country']}
Population: {self.forecast_data['city'].get('population', 'N/A')}
Timezone: UTC{self.forecast_data['city']['timezone']//3600:+d}

"""
        
        # Prepare data for plotting
        timestamps = []
        temps = []
        humidities = []
        pressures = []
        wind_speeds = []
        
        for i, forecast in enumerate(self.forecast_data['list'][:40]):  # First 40 periods (5 days)
            dt = datetime.fromtimestamp(forecast['dt'])
            timestamps.append(dt)
            temps.append(forecast['main']['temp'])
            humidities.append(forecast['main']['humidity'])
            pressures.append(forecast['main']['pressure'])
            wind_speeds.append(forecast['wind']['speed'])
            
            if i % 8 == 0:  # Show every 24 hours (8 periods)
                forecast_report += f"""
{'-'*70}
Date/Time: {dt.strftime('%Y-%m-%d %H:%M')}
Temperature: {forecast['main']['temp']}°C (Feels like: {forecast['main']['feels_like']}°C)
Min/Max: {forecast['main']['temp_min']}°C / {forecast['main']['temp_max']}°C
Humidity: {forecast['main']['humidity']}%
Pressure: {forecast['main']['pressure']} hPa
Weather: {forecast['weather'][0]['main']} - {forecast['weather'][0]['description']}
Wind: {forecast['wind']['speed']} m/s, Direction: {forecast['wind'].get('deg', 'N/A')}°
Clouds: {forecast['clouds']['all']}%
"""
        
        self.forecast_text.delete(1.0, tk.END)
        self.forecast_text.insert(1.0, forecast_report)
        
        # Create forecast plot
        self.plot_forecast_data(timestamps, temps, humidities, pressures, wind_speeds)
    
    def plot_forecast_data(self, timestamps, temps, humidities, pressures, wind_speeds):
        # Clear axis
        self.forecast_ax.clear()
        
        # Create subplots within the axis
        ax1 = self.forecast_ax
        
        # Plot temperature
        color = 'tab:red'
        ax1.set_xlabel('Date/Time')
        ax1.set_ylabel('Temperature (°C)', color=color)
        ax1.plot(timestamps, temps, color=color, marker='o', linewidth=2, label='Temperature')
        ax1.tick_params(axis='y', labelcolor=color)
        ax1.grid(True, alpha=0.3)
        
        # Create second y-axis for humidity
        ax2 = ax1.twinx()
        color = 'tab:blue'
        ax2.set_ylabel('Humidity (%)', color=color)
        ax2.plot(timestamps, humidities, color=color, linestyle='--', marker='s', 
                linewidth=2, label='Humidity')
        ax2.tick_params(axis='y', labelcolor=color)
        
        # Create third y-axis for wind speed (on right side)
        ax3 = ax1.twinx()
        ax3.spines['right'].set_position(('outward', 60))
        color = 'tab:green'
        ax3.set_ylabel('Wind Speed (m/s)', color=color)
        ax3.plot(timestamps, wind_speeds, color=color, linestyle=':', marker='^',
                linewidth=2, label='Wind Speed')
        ax3.tick_params(axis='y', labelcolor=color)
        
        # Add pressure as scatter on secondary axis
        ax4 = ax1.twinx()
        ax4.spines['right'].set_position(('outward', 120))
        color = 'tab:purple'
        ax4.set_ylabel('Pressure (hPa)', color=color)
        scatter = ax4.scatter(timestamps, pressures, color=color, s=50, 
                            alpha=0.6, label='Pressure')
        ax4.tick_params(axis='y', labelcolor=color)
        
        # Format x-axis dates
        ax1.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%m/%d\n%H:%M'))
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Add title and legend
        ax1.set_title(f'5-Day Forecast - {self.weather_data["name"]}', fontweight='bold', pad=20)
        
        # Combine legends
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        lines3, labels3 = ax3.get_legend_handles_labels()
        lines4, labels4 = ax4.get_legend_handles_labels()
        ax1.legend(lines1 + lines2 + lines3 + lines4, 
                  labels1 + labels2 + labels3 + labels4,
                  loc='upper left', bbox_to_anchor=(0, -0.15), ncol=4)
        
        self.forecast_fig.tight_layout()
        self.forecast_canvas.draw()
    
    def save_to_csv(self):
        if not self.weather_data:
            messagebox.showwarning("No Data", "Please fetch weather data first!")
            return
        
        try:
            # Create DataFrame
            data = self.weather_data
            df_data = {
                'city': data['name'],
                'country': data['sys']['country'],
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'temperature_c': data['main']['temp'],
                'feels_like_c': data['main']['feels_like'],
                'temp_min_c': data['main']['temp_min'],
                'temp_max_c': data['main']['temp_max'],
                'pressure_hpa': data['main']['pressure'],
                'humidity_percent': data['main']['humidity'],
                'wind_speed_ms': data['wind']['speed'],
                'wind_deg': data['wind'].get('deg', 'N/A'),
                'weather': data['weather'][0]['main'],
                'description': data['weather'][0]['description'],
                'clouds_percent': data['clouds']['all'],
                'visibility_m': data.get('visibility', 'N/A'),
                'sunrise': datetime.fromtimestamp(data['sys']['sunrise']).strftime('%H:%M:%S'),
                'sunset': datetime.fromtimestamp(data['sys']['sunset']).strftime('%H:%M:%S')
            }
            
            df = pd.DataFrame([df_data])
            
            # Save to CSV
            filename = f"weather_{data['name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            df.to_csv(filename, index=False)
            
            messagebox.showinfo("Success", f"Weather data saved to:\n{filename}")
            self.status_var.set(f"Data saved to {filename}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save CSV: {str(e)}")
    
    def export_report(self):
        if not self.weather_data:
            messagebox.showwarning("No Data", "Please fetch weather data first!")
            return
        
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            city = self.weather_data['name']
            
            # Save as JSON
            json_file = f"weather_report_{city}_{timestamp}.json"
            with open(json_file, 'w') as f:
                json.dump(self.weather_data, f, indent=4)
            
            # Save plots as PNG
            plot_file = f"weather_plots_{city}_{timestamp}.png"
            self.fig.savefig(plot_file, dpi=150, bbox_inches='tight')
            
            if self.forecast_data:
                forecast_plot = f"forecast_plot_{city}_{timestamp}.png"
                self.forecast_fig.savefig(forecast_plot, dpi=150, bbox_inches='tight')
            
            messagebox.showinfo("Export Complete", 
                              f"Reports exported:\n"
                              f"1. {json_file}\n"
                              f"2. {plot_file}\n"
                              f"3. Forecast data included")
            
            self.status_var.set("Reports exported successfully")
        
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {str(e)}")
    
    def save_plot(self):
        if not self.weather_data:
            messagebox.showwarning("No Data", "Please fetch weather data first!")
            return
        
        try:
            city = self.weather_data['name']
            filename = f"weather_plot_{city}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            self.fig.savefig(filename, dpi=150, bbox_inches='tight')
            messagebox.showinfo("Success", f"Plot saved as:\n{filename}")
            self.status_var.set(f"Plot saved to {filename}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save plot: {str(e)}")
    
    def clear_data(self):
        self.weather_data = None
        self.forecast_data = None
        
        # Clear text areas
        self.weather_text.delete(1.0, tk.END)
        self.forecast_text.delete(1.0, tk.END)
        
        # Clear plots
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
        self.forecast_ax.clear()
        
        # Refresh canvases
        self.canvas.draw()
        self.forecast_canvas.draw()
        
        self.status_var.set("Data cleared. Ready for new search.")

def main():
    print("=" * 70)
    print("WEATHER DASHBOARD WITH PLOT DIAGRAMS - TASK 1")
    print("=" * 70)
    print("\nFeatures:")
    print("1. Search any city worldwide")
    print("2. View current weather data")
    print("3. Interactive plot diagrams (4 different visualizations)")
    print("4. 5-day forecast with trend analysis")
    print("5. Export data in multiple formats")
    print("=" * 70)
    
    # Create and run application
    root = tk.Tk()
    app = WeatherDashboard(root)
    root.mainloop()

if __name__ == "__main__":
    main()