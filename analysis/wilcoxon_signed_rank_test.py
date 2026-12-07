import pandas as pd
from scipy.stats import rankdata, wilcoxon
import matplotlib.pyplot as plt
import seaborn as sns

# Create the DataFrame from your data
data = {
    'Participants': ['P1', 'P2', 'P2', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9', 'P10', 'P11'],
    'W/O System': [39.66666667, 14.66666667, 21.66666667, 32, 30.33333333, 28.33333333, 0.333333333, 48, 24, 23.33333333, 29.66666667],
    'W/ System': [31.33333333, 27, 13, 20.66666667, 31.66666667, 15.66666667, 9.333333333, 10.33333333, 33.33333333, 17, 39.33333333]
}

df = pd.DataFrame(data)

# Calculate the differences
df['Difference'] = df['W/O System'] - df['W/ System']
df['Abs. Difference'] = df['Difference'].abs()

# Rank the absolute differences with ties handling
df['Rank'] = rankdata(df['Abs. Difference'])

# Assign ranks to positive and negative differences
df['Pos. Rank'] = df.apply(lambda row: row['Rank'] if row['Difference'] > 0 else 0, axis=1)
df['Neg. Rank'] = df.apply(lambda row: row['Rank'] if row['Difference'] < 0 else 0, axis=1)

# Calculate the sums of positive and negative ranks
pos_rank_sum = df['Pos. Rank'].sum()
neg_rank_sum = df['Neg. Rank'].sum()

# Perform the Wilcoxon Signed-Rank Test
stat, p_value = wilcoxon(df['W/O System'], df['W/ System'])

print(df)
print('Sum of Positive Ranks:', pos_rank_sum)
print('Sum of Negative Ranks:', neg_rank_sum)
print('Wilcoxon Signed-Rank Test Statistic:', stat)
print('p-value:', p_value)

# Plotting
plt.figure(figsize=(18, 6))

# Bar chart for positive and negative ranks
plt.subplot(1, 3, 1)
sns.barplot(x=['Positive Ranks', 'Negative Ranks'], y=[pos_rank_sum, neg_rank_sum], palette='viridis', hue=['Positive', 'Negative'])
plt.title('Sum of Positive and Negative Ranks')
plt.ylabel('Sum of Ranks')
plt.ylim(0, max(pos_rank_sum, neg_rank_sum) + 10)

# Line plot for System 1 and System 3 comparisons
plt.subplot(1, 3, 2)
melted_df = pd.melt(df, id_vars='Participants', value_vars=['W/O System', 'W/ System'], var_name='System', value_name='value')
sns.lineplot(x='Participants', y='value', hue='System', data=melted_df, marker='o')
plt.title('Comparison of W/O System and W/ System')
plt.xticks(rotation=0)
plt.ylabel('Value')
plt.legend(title='System')

# Box plot for System 1 and System 3
plt.subplot(1, 3, 3)
sns.boxplot(x='System', y='value', data=melted_df, palette='viridis', hue='System', legend=False)
plt.title('Box Plot of W/O System vs. W/ System')
plt.xlabel('System')
plt.ylabel('Value')

plt.tight_layout()
plt.show()
