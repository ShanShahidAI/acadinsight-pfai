"""Academic calculations are deterministic, not machine learning."""
import math

def number(value, name, low, high):
    try: n=float(value)
    except (TypeError,ValueError): raise ValueError(f'{name} must be a number')
    if not math.isfinite(n) or not low<=n<=high: raise ValueError(f'{name} must be between {low} and {high}')
    return n

def integer(value,name,low,high):
    n=number(value,name,low,high)
    if not n.is_integer(): raise ValueError(f'{name} must be a whole number')
    return int(n)

# Demonstration grading table, not verified Riphah policy.
GRADE_TABLE=[(85,4.0,'A'),(80,3.7,'A-'),(75,3.3,'B+'),(70,3.0,'B'),(65,2.7,'B-'),(60,2.3,'C+'),(55,2.0,'C'),(50,1.0,'D'),(0,0.0,'F')]
def grade(score):
    for minimum,points,label in GRADE_TABLE:
        if score>=minimum: return label,points

def subject_result(subject):
    components=subject.get('assessments',[])
    total=sum(x['weight'] for x in components)
    completed=bool(components) and abs(total-100)<1e-6
    earned=sum(x['obtained']/x['maximum']*x['weight'] for x in components)
    label,points=grade(earned) if completed else ('Pending',None)
    held=sum(x['held'] for x in subject.get('attendance',[])); attended=sum(x['attended'] for x in subject.get('attendance',[]))
    return {**subject,'weight_total':round(total,2),'score':round(earned,2) if completed else None,'earned_weighted':round(earned,2),'grade':label,'points':points,'held':held,'attended':attended,'attendance_pct':round(attended/held*100,2) if held else None}

def gpa(subjects,previous_gpa=0,previous_credits=0):
    graded=[s for s in subjects if s['points'] is not None]; credits=sum(s['credits'] for s in graded); points=sum(s['credits']*s['points'] for s in graded)
    return {'gpa':round(points/credits,3) if credits else None,'graded_credits':credits,'cgpa':round((points+previous_gpa*previous_credits)/(credits+previous_credits),3) if credits+previous_credits else None,'pending':len(subjects)-len(graded)}

def recommendations(result):
    x=result['inputs']; tips=[]
    if x['Attendance']<80: tips.append('Aim for regular attendance and review missed classes.')
    if x['Hours_Studied']<20: tips.append('Try a weekly study schedule with focused review sessions.')
    if x['Previous_Scores']<70: tips.append('Review earlier weak topics and practice past questions.')
    if x['Sleep_Hours']<7: tips.append('Keep a consistent sleep routine and avoid late-night cramming.')
    if x['Motivation_Level']=='Low': tips.append('Set small achievable goals and track progress.')
    if x['Access_to_Resources']=='Low': tips.append('Explore library, course notes and available learning resources.')
    if not tips: tips.append('Maintain your current routine and regularly review progress.')
    return tips
