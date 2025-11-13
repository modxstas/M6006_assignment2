from shiny import App, render, ui, reactive
import pandas as pd
import matplotlib.pyplot as plt

# Load data and reach same AttendedNum column as in Exercise 2 step 6
df = pd.read_csv('attendance_anonymised-1.csv').rename(columns={'Long Description':'Module Name','Planned Start Date':'Date','is Positive':'Has Attended',})
df['Date'] = pd.to_datetime(df['Date'])
df['AttendedNum'] = df['Has Attended'].astype(str).str.strip().str.upper().dropna().map({'Y': 1, 'N': 0})

# UI
app_ui = ui.page_fluid(
    # Add title
    ui.h2('Module Attendance Over Time'),
    # Provide an interactive module selector which allows multiple selections
    ui.input_selectize('modules',
        'Select Module(s):', choices=sorted(df['Module Name'].unique()), multiple=True),
    # Produce a plot
    ui.output_plot('attendance_plot')
)

# Server
def server(input, output, session):
    @reactive.Calc
    # Select data needed for the graph given modules selected
    def filtered_data():
        selected = input.modules()
        if not selected:
            return pd.DataFrame()
        return df[df['Module Name'].isin(selected)]
    
    @output
    @render.plot
    # Create the plot requested by selecting modules
    def attendance_plot():
        data = filtered_data()
        if data.empty:
            return plt.figure()  # Return nothing if no modules selected
        
        # Calculate attendance rate over time
        grouped = (
            data.groupby(['Module Name', 'Date'])['AttendedNum']
            .mean()
            .reset_index()
            .sort_values('Date')
        )
        grouped['AttendedNum'] *= 100

        # Plot
        fig, ax = plt.subplots()
        for module, sub in grouped.groupby('Module Name'):
            ax.plot(sub['Date'], sub['AttendedNum'], label=module)
        ax.set_title('Module Attendance Over Time')
        ax.set_xlabel('Date')
        ax.set_ylabel('Attendance Rate (%)')
        ax.legend(title='Module')
        return fig

# App
app = App(app_ui, server)
