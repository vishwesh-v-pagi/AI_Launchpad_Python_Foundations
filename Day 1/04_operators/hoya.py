salary = int(input("Enter your salary: "))
tax = int(input("Enter your tax amount: "))

def eligibility(salary, tax):
    taxRate = (tax / salary) * 100
    return salary > 20000 and taxRate >= 10 

if eligibility(salary, tax):
    print("Eligible for Bonus")
else:
    print("Not eligible for Bonus")


print("Monthly Salary: ", salary/12)
print("Tax Rate: ", (tax/salary)*100, "%")
print("Tax Amount: ", tax)
print("Net Salary: ", salary-tax)
print("Bonus Amount: ", salary*0.1)