import matplotlib.pyplot as plt
import numpy as np

def plot_metrics():
    metrics = ['Accuracy', 'Precision', 'Recall']
    values = [94.2, 91.8, 89.6]

    plt.figure()
    plt.bar(metrics, values)
    plt.xlabel('Metrics')
    plt.ylabel('Percentage')
    plt.title('ANN Performance Metrics')
    plt.show()
