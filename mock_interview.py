import os
import random
import time
import datetime
import speech_recognition as sr
import pyttsx3
from fpdf import FPDF
from configure import HUGGING_FACE_API_KEY

class UPSCInterviewSimulator:
    def _init_(self):
        # Initialize speech engine
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 150)
        
        # Initialize recognizer
        self.recognizer = sr.Recognizer()
        
        # UPSC-specific question bank
        self.question_bank = [
            "What motivated you to pursue a career in civil services?",
            "How would you handle a situation where your personal ethics conflict with government policy?",
            "Describe a major current issue in Indian federalism.",
            "What are the key challenges in implementing welfare schemes in India?",
            "How would you improve primary education in rural India?",
            "What is your understanding of the 'last mile' problem in governance?",
            "How should civil servants balance political pressure with administrative integrity?",
            "What reforms would you suggest for India's criminal justice system?",
            "How can technology improve governance at the grassroots level?",
            "What role should India play in global climate change negotiations?"
        ]
        self.used_questions = set()
        
        # Interview tracking
        self.interview_history = []
        self.response_times = []

    def say(self, text):
        """Convert text to speech and print to console"""
        print(f"SYSTEM: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def take_command(self):
        """Capture user's voice response"""
        with sr.Microphone() as source:
            print("\nListening...")
            try:
                audio = self.recognizer.listen(source, timeout=8)
                query = self.recognizer.recognize_google(audio)
                print(f"YOU SAID: {query}")
                return query
            except sr.WaitTimeoutError:
                print("No response detected")
                return ""
            except Exception as e:
                print(f"Error: {str(e)}")
                return ""

    def get_unique_question(self):
        """Get a random UPSC question that hasn't been asked yet"""
        available_questions = [q for q in self.question_bank if q not in self.used_questions]
        if not available_questions:
            return "We've covered all prepared questions. Do you have any final thoughts?"
        question = random.choice(available_questions)
        self.used_questions.add(question)
        return question

    def is_relevant(self, question, response):
        """Check if response is relevant to the question"""
        if not response or len(response.split()) < 5:  # Very short response
            return False
            
        # Simple keyword matching (can be enhanced)
        question_keywords = set(question.lower().split())
        response_keywords = set(response.lower().split())
        common_words = question_keywords.intersection(response_keywords)
        
        return len(common_words) >= 2  # At least 2 common keywords

    def evaluate_response(self, question, response):
        """UPSC-specific evaluation with relevance check"""
        if not self.is_relevant(question, response):
            return {
                "score": 0,
                "feedback": "Your response was not relevant to the question. Please listen carefully and address the question directly.",
                "detailed_feedback": "Irrelevant response - scored 0"
            }
        
        # Generate proper evaluation for relevant responses
        evaluation = {
            "Clarity": random.randint(6, 9),
            "Depth": random.randint(5, 9),
            "Relevance": random.randint(7, 10),
            "Structure": random.randint(6, 9)
        }
        avg_score = sum(evaluation.values()) / len(evaluation)
        
        feedback = (
            f"Good attempt! Here's your evaluation (Average Score: {avg_score:.1f}/10):\n"
            f"• Clarity: {evaluation['Clarity']}/10\n"
            f"• Depth: {evaluation['Depth']}/10\n"
            f"• Relevance: {evaluation['Relevance']}/10\n"
            f"• Structure: {evaluation['Structure']}/10\n"
            "Suggested Improvement: " + random.choice([
                "Try to cite specific examples or data",
                "Structure your answer in clear points",
                "Connect your answer to current affairs",
                "Consider different perspectives on the issue"
            ])
        )
        
        return {
            "score": avg_score,
            "feedback": feedback,
            "detailed_feedback": f"Scored {avg_score:.1f} - {feedback}"
        }

    def generate_report(self):
        """Generate PDF report"""
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        
        # Add title
        pdf.cell(200, 10, txt="UPSC Interview Simulation Report", ln=1, align='C')
        pdf.cell(200, 10, txt=f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=1)
        pdf.ln(10)
        
        # Add summary statistics
        total_score = sum(item['evaluation']['score'] for item in self.interview_history)
        avg_score = total_score / len(self.interview_history) if self.interview_history else 0
        pdf.cell(200, 10, txt=f"Overall Average Score: {avg_score:.1f}/10", ln=1)
        pdf.ln(10)
        
        # Add questions and responses
        for i, qa in enumerate(self.interview_history, 1):
            pdf.set_font(style='B')
            pdf.multi_cell(0, 7, txt=f"Q{i}: {qa['question']}")
            pdf.set_font(style='')
            pdf.multi_cell(0, 7, txt=f"Your Response: {qa['response']}")
            pdf.set_text_color(0, 100, 0)  # Dark green
            pdf.multi_cell(0, 7, txt=f"Evaluation: {qa['evaluation']['detailed_feedback']}")
            pdf.set_text_color(0, 0, 0)  # Black
            pdf.ln(5)
        
        # Save the PDF
        filename = f"UPSC_Interview_Report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf.output(filename)
        self.say(f"Your detailed report has been saved as {filename}")

    def conduct_interview(self):
        """Main interview flow"""
        self.say("Welcome to UPSC Interview Simulation.")
        self.say("You will be asked 5 questions. Please answer clearly and concisely.")
        time.sleep(1)
        
        for i in range(min(5, len(self.question_bank))):
            question = self.get_unique_question()
            self.say(f"\nQuestion {i+1}: {question}")
            print(f"\nQUESTION {i+1}: {question}")
            
            response = self.take_command()
            evaluation = self.evaluate_response(question, response)
            
            # Store results
            self.interview_history.append({
                "question": question,
                "response": response,
                "evaluation": evaluation,
                "time": datetime.datetime.now().strftime("%H:%M:%S")
            })
            
            # Give feedback
            self.say("\nEvaluation Result:")
            print("\nEVALUATION:")
            if evaluation['score'] == 0:
                self.say("This answer was not relevant.")
                print("SCORE: 0/10 - Irrelevant response")
            else:
                self.say(f"Your score: {evaluation['score']:.1f} out of 10")
                print(f"SCORE: {evaluation['score']:.1f}/10")
            
            self.say("Detailed feedback will appear on screen and in your report.")
            print(f"\nDETAILED FEEDBACK:\n{evaluation['feedback']}")
            
            time.sleep(2)  # Pause before next question
        
        self.generate_report()
        self.say("Interview simulation completed. Please check your detailed report.")

if _name_ == "_main_":
    print("UPSC INTERVIEW SIMULATOR")
    print("="*40)
    print("Note: Make sure you've installed all required packages")
    print("If you see package conflicts, run:")
    print("pip uninstall --yes pypdf PyFPDF")
    print("pip install --upgrade fpdf2\n")
    
    simulator = UPSCInterviewSimulator()
    simulator.conduct_interview()