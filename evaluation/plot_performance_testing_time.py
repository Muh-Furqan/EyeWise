import pandas as pd
import matplotlib.pyplot as plt

# Provided data
data = {
    "Selected time": [1]*10 + [2]*10 + [3]*10,
    "Run Th": list(range(1, 11))*3,
    "time differences (D,y-D,x) (ms)": [
        0.072, 0.043166667, 0.038, 0.0565, 0.059666667, 0.059666667, 0.044833333, 0.034333333, 0.048166667, 0.049666667,
        0.243, 0.361, 0.209666667, 0.232333333, 0.3445, 0.228, 0.239, 0.239666667, 0.233666667, 0.226,
        0.544, 0.337, 0.545, 0.3135, 0.337, 0.304, 0.327, 0.349, 0.357, 0.4275
    ],
    "CPU usage": [0.00]*30,
    "Memory usage": [
        48.63, 48.28, 48.63, 48.33, 48.63, 48.27, 47.15, 47.03, 47.58, 47.87,
        47.97, 47.70, 48.33, 46.83, 46.90, 47.33, 48.63, 47.27, 47.47, 47.33,
        49.60, 31.53, 46.60, 47.15, 47.95, 47.35, 47.60, 47.50, 48.85, 47.15
    ],
    "Disk Read (bytes)": [
        11036108715, 11040495360, 11042733227, 11053375488, 11066276011, 11068892160, 11072634880, 11082998784, 11092604757, 11099271936,
        25056147115, 25100416000, 25108965035, 25113094997, 25114991616, 25126725632, 25133873835, 25138062677, 25140837376, 25620338347,
        25573060096, 25579385856, 25584339968, 25589539328, 25601800192, 25605812736, 25608623616, 25610113536, 25614392832, 25618432768
    ],
    "Disk Write (bytes)": [
        3493770069, 3535600725, 3596295509, 3631589632, 3678777515, 3746038272, 3791219371, 3822908331, 3870302379, 3930290603,
        10030758741, 10069165568, 10138640555, 10211036331, 10238065152, 10279105536, 10335906645, 10394575360, 10433755989, 12109776896,
        11524551168, 11628587520, 11667047424, 11723668992, 11799479808, 11870631424, 11908259584, 11947468800, 12012351488, 12072534016
    ],
    "Network sent (bytes)": [
        23587358.67, 24239749.33, 24938105.17, 25569852.5, 26254444.17, 26835700, 27481994.5, 28051087.33, 28776013, 29546582.67,
        57101296.33, 57692771, 58553931.33, 59217325, 59779897, 60436757, 61214599, 61897059, 62648689, 85724618,
        77076665, 78786294.5, 79349968, 80253116, 81023054.5, 81898285.5, 82602111, 83336001, 84141019, 84979500.5
    ],
    "Network received (bytes)": [
        175331316.5, 186298625.8, 195749432, 205115714.3, 214356225.8, 223227217, 232673035.2, 241094943, 249761640, 258408499.7,
        731854818.7, 745667007.5, 764787456.7, 781152073.3, 794953614.5, 813632334, 832294476, 849728731.3, 866978054, 1313413829,
        1163455380, 1185323903, 1198016197, 1218667442, 1232463829, 1246538313, 1260261506, 1273365056, 1286644832, 1300411602
    ]
}

# Convert to DataFrame
df = pd.DataFrame(data)

# Plotting the first graph (Line plot)
plt.figure(figsize=(14, 7))

plt.subplot(1, 2, 1)  # 1 row, 2 columns, 1st subplot
for time in df["Selected time"].unique():
    subset = df[df["Selected time"] == time]
    plt.plot(subset["Run Th"], subset["time differences (D,y-D,x) (ms)"], marker='o', linestyle='-', label=f'Selected time {time}')

plt.xlabel('Running')
plt.ylabel('Time differences (ms)')
plt.title('Time Differences vs. Running')
plt.grid(True)
plt.legend()

# Plotting the second graph (Box plot)
plt.subplot(1, 2, 2)  # 1 row, 2 columns, 2nd subplot
df.boxplot(column="time differences (D,y-D,x) (ms)", by="Selected time", patch_artist=True)
plt.ylabel('Time differences (ms)')
plt.title('Box Plot of Time Differences by Selected Time')
plt.suptitle('')  # Suppress the default title
plt.grid(True)

# Show plots
plt.tight_layout()
plt.show()

# Plotting the third graph (Memory usage vs. Run Th for each Selected time)
plt.figure(figsize=(14, 7))

plt.subplot(1, 2, 1)  # 1 row, 2 columns, 1st subplot
for time in df["Selected time"].unique():
    subset = df[df["Selected time"] == time]
    plt.plot(subset["Run Th"], subset["Memory usage"], marker='o', linestyle='-', label=f'Selected time {time}')

plt.xlabel('Running')
plt.ylabel('Memory usage (%)')
plt.title('Memory Usage vs. Running')
plt.grid(True)
plt.legend()

# Plotting the fourth graph (Box plot for Memory usage)
plt.subplot(1, 2, 2)  # 1 row, 2 columns, 2nd subplot
df.boxplot(column="Memory usage", by="Selected time", patch_artist=True)
plt.ylabel('Memory usage (%)')
plt.title('Box Plot of Memory Usage by Selected Time')
plt.suptitle('')  # Suppress the default title
plt.grid(True)

# Show plots
plt.tight_layout()
plt.show()

# Plotting the fifth graph (Disk Read (bytes) vs. Run Th for each Selected time)
plt.figure(figsize=(14, 7))

plt.subplot(1, 2, 1)  # 1 row, 2 columns, 1st subplot
for time in df["Selected time"].unique():
    subset = df[df["Selected time"] == time]
    plt.plot(subset["Run Th"], subset["Disk Read (bytes)"], marker='o', linestyle='-', label=f'Selected time {time}')

plt.xlabel('Running')
plt.ylabel('Disk Read (bytes)')
plt.title('Disk Read vs. Running')
plt.grid(True)
plt.legend()

# Plotting the sixth graph (Box plot for Disk Read (bytes))
plt.subplot(1, 2, 2)  # 1 row, 2 columns, 2nd subplot
df.boxplot(column="Disk Read (bytes)", by="Selected time", patch_artist=True)
plt.ylabel('Disk Read (bytes)')
plt.title('Box Plot of Disk Read by Selected Time')
plt.suptitle('')  # Suppress the default title
plt.grid(True)

# Show plots
plt.tight_layout()
plt.show()

# Plotting the seventh graph (Disk Write (bytes) vs. Run Th for each Selected time)
plt.figure(figsize=(14, 7))

plt.subplot(1, 2, 1)  # 1 row, 2 columns, 1st subplot
for time in df["Selected time"].unique():
    subset = df[df["Selected time"] == time]
    plt.plot(subset["Run Th"], subset["Disk Write (bytes)"], marker='o', linestyle='-', label=f'Selected time {time}')

plt.xlabel('Running')
plt.ylabel('Disk Write (bytes)')
plt.title('Disk Write vs. Running')
plt.grid(True)
plt.legend()

# Plotting the eighth graph (Box plot for Disk Write (bytes))
plt.subplot(1, 2, 2)  # 1 row, 2 columns, 2nd subplot
df.boxplot(column="Disk Write (bytes)", by="Selected time", patch_artist=True)
plt.ylabel('Disk Write (bytes)')
plt.title('Box Plot of Disk Write by Selected Time')
plt.suptitle('')  # Suppress the default title
plt.grid(True)

# Show plots
plt.tight_layout()
plt.show()

# Plotting the ninth graph (Network sent (bytes) vs. Run Th for each Selected time)
plt.figure(figsize=(14, 7))

plt.subplot(1, 2, 1)  # 1 row, 2 columns, 1st subplot
for time in df["Selected time"].unique():
    subset = df[df["Selected time"] == time]
    plt.plot(subset["Run Th"], subset["Network sent (bytes)"], marker='o', linestyle='-', label=f'Selected time {time}')

plt.xlabel('Running')
plt.ylabel('Network sent (bytes)')
plt.title('Network Sent vs. Running')
plt.grid(True)
plt.legend()

# Plotting the tenth graph (Box plot for Network sent (bytes))
plt.subplot(1, 2, 2)  # 1 row, 2 columns, 2nd subplot
df.boxplot(column="Network sent (bytes)", by="Selected time", patch_artist=True)
plt.ylabel('Network sent (bytes)')
plt.title('Box Plot of Network Sent by Selected Time')
plt.suptitle('')  # Suppress the default title
plt.grid(True)

# Show plots
plt.tight_layout()
plt.show()

# Plotting the eleventh graph (Network received (bytes) vs. Run Th for each Selected time)
plt.figure(figsize=(14, 7))

plt.subplot(1, 2, 1)  # 1 row, 2 columns, 1st subplot
for time in df["Selected time"].unique():
    subset = df[df["Selected time"] == time]
    plt.plot(subset["Run Th"], subset["Network received (bytes)"], marker='o', linestyle='-', label=f'Selected time {time}')

plt.xlabel('Running')
plt.ylabel('Network received (bytes)')
plt.title('Network Received vs. Running')
plt.grid(True)
plt.legend()

# Plotting the twelfth graph (Box plot for Network received (bytes))
plt.subplot(1, 2, 2)  # 1 row, 2 columns, 2nd subplot
df.boxplot(column="Network received (bytes)", by="Selected time", patch_artist=True)
plt.ylabel('Network received (bytes)')
plt.title('Box Plot of Network Received by Selected Time')
plt.suptitle('')  # Suppress the default title
plt.grid(True)

# Show plots
plt.tight_layout()
plt.show()
