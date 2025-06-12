import json
import matplotlib.pyplot as plt

def analyze_report(filename):
    with open(filename) as f:
        data = json.load(f)
    
    # Generate simple visualization
    plt.figure(figsize=(10,5))
    plt.bar(range(len(data['questions'])), data['response_times'])
    plt.title('Response Times per Question')
    plt.ylabel('Seconds')
    plt.savefig('interview_analysis.png')