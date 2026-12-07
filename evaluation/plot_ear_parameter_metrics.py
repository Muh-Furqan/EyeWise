import matplotlib.pyplot as plt

# Data
ear_cf = [1, 2, 3, 4, 5, 6, 7, 8, 9]
accuracy_glasses = [0.913430421, 0.9375, 0.951254045, 0.968042071, 0.977953074, 0.981796117, 0.987459547, 0.988066343, 0.988673139]
accuracy_without_glasses = [0.979182226, 0.984503361, 0.986930545, 0.991038088, 0.994492158, 0.997946229]
auc_glasses = [0.477103401, 0.48827842, 0.487761875, 0.491274892, 0.492663542, 0.493593655, 0.496440919, 0.496745983, 0.497051047]
auc_without_glasses = [0.499156631, 0.501844043, 0.5030821, 0.49849737, 0.498922818, 0.499252755]
f1_glasses = [0.009259259, 0.006430868, None, None, None, None, None, None, None]
f1_without_glasses = [0.008888889, 0.011904762, 0.014084507, None, None, None, None, None, None]

# Prepare data for plotting
ear_cf_trimmed = ear_cf[:len(accuracy_without_glasses)]  # Adjusted list length for consistent plotting
f1_glasses_valid = [v if v is not None else 0 for v in f1_glasses[:len(accuracy_without_glasses)]]
f1_without_glasses_valid = [v if v is not None else 0 for v in f1_without_glasses[:len(accuracy_without_glasses)]]

# Plot accuracy
plt.figure(figsize=(18, 6))

plt.subplot(1, 3, 1)
plt.plot(ear_cf_trimmed, accuracy_glasses[:len(accuracy_without_glasses)], marker='o', label='Glasses')
plt.plot(ear_cf_trimmed, accuracy_without_glasses, marker='o', label='Without Glasses')
plt.xlabel('EYE_AR_CONSEC_FRAMES ')
plt.ylabel('Accuracy')
plt.title('Accuracy vs EYE_AR_CONSEC_FRAMES')
plt.legend()

# Plot AUC
plt.subplot(1, 3, 2)
plt.plot(ear_cf_trimmed, auc_glasses[:len(accuracy_without_glasses)], marker='o', label='Glasses')
plt.plot(ear_cf_trimmed, auc_without_glasses, marker='o', label='Without Glasses')
plt.xlabel('EYE_AR_CONSEC_FRAMES')
plt.ylabel('AUC')
plt.title('AUC vs EYE_AR_CONSEC_FRAMES')
plt.legend()

# Plot F1 Score
plt.subplot(1, 3, 3)
plt.plot(ear_cf_trimmed, f1_glasses_valid, marker='o', label='Glasses')
plt.plot(ear_cf_trimmed, f1_without_glasses_valid, marker='o', label='Without Glasses')
plt.xlabel('EYE_AR_CONSEC_FRAMES')
plt.ylabel('F1 Score')
plt.title('F1 Score vs EYE_AR_CONSEC_FRAMES')
plt.legend()

plt.tight_layout()
plt.show()
