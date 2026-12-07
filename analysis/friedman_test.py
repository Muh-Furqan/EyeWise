import pandas as pd
from scipy.stats import friedmanchisquare
import matplotlib.pyplot as plt
import seaborn as sns

# Create the DataFrame from your data
data = {
    'name': ['P1', 'P2', 'P3', 'P4', 'P5', 
             'P6', 'P7', 'P8', 'P9', 
             'P10', 'P11'],
    'System 1': [39.66666667, 14.66666667, 21.66666667, 32, 
                 30.33333333, 28.33333333, 0.333333333, 48, 24, 23.33333333, 29.66666667],
    'System 2': [59.66666667, 21.66667, 23.66666667, 42.33333333, 
                 59.66666667, 38.66666667, 35.33333333, 41.33333333, 41.66666667, 54.33333333, 57.66666667],
    'System 3': [31.33333333, 27, 13, 20.66666667, 
                 31.66666667, 15.66666667, 9.333333333, 10.33333333, 33.33333333, 17, 39.33333333]
}

df = pd.DataFrame(data)

# Perform the Friedman test
stat, p_value = friedmanchisquare(df['System 1'], df['System 2'], df['System 3'])

print("Friedman Test Statistic:", stat)
print("p-value:", p_value)

# Plotting
plt.figure(figsize=(15, 10))

# Box plot for System 1, System 2, and System 3
plt.subplot(2, 2, 1)
sns.boxplot(data=df[['System 1', 'System 2', 'System 3']], palette='viridis')
plt.title('Box Plot of System 1, System 2, and System 3')
plt.ylabel('Value')

# Bar plot for the means of System 1, System 2, and System 3
plt.subplot(2, 2, 2)
df_mean = df[['System 1', 'System 2', 'System 3']].mean()
sns.barplot(x=df_mean.index, y=df_mean.values, palette='viridis')
plt.title('Mean Values of System 1, System 2, and System 3')
plt.ylabel('Mean Value')

# Line plot for System 1, System 2, and System 3
plt.subplot(2, 2, 3)
sns.lineplot(data=df[['System 1', 'System 2', 'System 3']], palette='viridis')
plt.title('Line Plot of System 1, System 2, and System 3')
plt.xlabel('Participant')
plt.ylabel('Value')

# Adding a legend
plt.subplot(2, 2, 4).axis('off')
plt.legend(['System 1', 'System 2', 'System 3'], loc='center')

plt.tight_layout()
plt.show()
