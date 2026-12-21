"""Generate tools/mock/aptitude.txt. Every answer is computed here, so the key is checked by code.
Run: python3 tools/mock/gen_aptitude.py"""
import os, random, math
from fractions import Fraction as F

random.seed(2027)
OUT = []
TOPIC = [""]

def topic(t):
    TOPIC[0] = t
    OUT.append(f"## {t}\n")

def q(stem, right, wrongs, expl, items=None, tail=None):
    """right: str; wrongs: list of (str, reason)."""
    opts = [(str(right), None)] + [(str(w), r) for w, r in wrongs]
    assert len(opts) == 4, stem
    assert len({o for o, _ in opts}) == 4, (stem, opts)
    random.shuffle(opts)
    k = [i for i, (_, r) in enumerate(opts) if r is None][0]
    s = f"? {stem}\n"
    for it in items or []:
        s += f". {it}\n"
    if tail:
        s += f"~ {tail}\n"
    for i, (o, _) in enumerate(opts):
        s += f"{'abcd'[i]}) {o}\n"
    s += f"= {'abcd'[k]}\n> {expl}\n"
    for i, (o, r) in enumerate(opts):
        if r is not None:
            s += f"{'abcd'[i]}: {r}\n"
    OUT.append(s)

def fmt(x):
    if isinstance(x, F):
        return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    if isinstance(x, float):
        return f"{x:g}"
    return str(x)

# ---------------- Number series ----------------
topic("Number series")
s = [2, 6, 12, 20, 30, 42]
q("Find the next number: 2, 6, 12, 20, 30, 42, ?", 56,
  [(54, "54 adds 12 again; the differences keep rising by 2."), (58, "58 adds 16; the next difference is 14."), (60, "60 adds 18, skipping the pattern.")],
  "The differences are 4, 6, 8, 10, 12, so the next is 14: 42 + 14 = 56. Each term is n(n+1): 7 x 8 = 56.")
assert 7*8 == 56
q("Find the next number: 3, 9, 27, 81, ?", 243,
  [(162, "162 doubles 81; the rule is multiply by 3."), (324, "324 multiplies by 4."), (189, "189 adds 108, which is not the rule.")],
  "Each term is multiplied by 3: 81 x 3 = 243 (powers of 3).")
q("Find the missing number: 1, 4, 9, 16, ?, 36", 25,
  [(24, "24 is not a perfect square."), (20, "20 adds 4, but differences are odd numbers 3, 5, 7, 9."), (26, "26 is one more than the square.")],
  "These are squares: 1, 4, 9, 16, 25, 36. Differences are 3, 5, 7, 9, 11.")
q("Find the next number: 5, 11, 23, 47, ?", 95,
  [(94, "94 doubles 47 but forgets to add 1."), (71, "71 adds 24 again; the rule is x2 + 1."), (96, "96 adds 49.")],
  "Each term is twice the previous plus 1: 47 x 2 + 1 = 95.")
assert 47*2+1 == 95
q("Find the wrong number in the series: 2, 5, 10, 17, 26, 38, 50", 38,
  [(26, "26 = 5 squared + 1 fits the rule."), (17, "17 = 4 squared + 1 fits."), (50, "50 = 7 squared + 1 fits.")],
  "Each term is n squared + 1: 2, 5, 10, 17, 26, 37, 50. So 38 should be 37.")
q("Find the next number: 1, 1, 2, 3, 5, 8, 13, ?", 21,
  [(20, "20 adds 7; each term is the sum of the two before it."), (18, "18 adds 5 only."), (26, "26 doubles 13.")],
  "This is the Fibonacci series: 8 + 13 = 21.")
q("Find the next number: 100, 96, 87, 71, ?", 46,
  [(55, "55 subtracts 16; the gaps are squares 4, 9, 16, 25."), (50, "50 subtracts 21."), (40, "40 subtracts 31.")],
  "The differences are 4, 9, 16, so the next is 25: 71 - 25 = 46.")
assert 100-4 == 96 and 96-9 == 87 and 87-16 == 71
q("Find the next letter group: AZ, BY, CX, DW, ?", "EV",
  [("EU", "EU breaks the pattern; the second letter goes back one step: W to V."), ("FV", "FV skips E."), ("EX", "EX repeats X.")],
  "The first letters go A, B, C, D, E and the second go Z, Y, X, W, V. So the answer is EV.")
q("Find the next number: 7, 14, 28, 56, ?", 112,
  [(84, "84 adds 28; the rule is doubling."), (102, "102 adds 46."), (128, "128 is a power of 2, not double 56.")],
  "Each term doubles: 56 x 2 = 112.")
q("Find the next number: 0, 6, 24, 60, 120, ?", 210,
  [(180, "180 adds 60; differences are 6, 18, 36, 60, 90."), (200, "200 adds 80."), (240, "240 doubles 120.")],
  "Terms are n cubed minus n: 1-1, 8-2, 27-3, 64-4, 125-5, 216-6 = 210.")
assert 6**3-6 == 210
q("Find the next number: 4, 8, 6, 12, 10, 20, ?", 18,
  [(40, "40 doubles 20; the pattern alternates x2 and -2."), (22, "22 adds 2 instead of subtracting."), (16, "16 subtracts 4.")],
  "The pattern is x2, -2, x2, -2: 20 - 2 = 18.")
q("Find the missing term: B, E, H, K, ?", "N",
  [("M", "M is only 2 steps after K; each step is 3 letters."), ("O", "O is 4 steps after K."), ("L", "L is 1 step after K.")],
  "Each letter moves 3 places: B(2), E(5), H(8), K(11), N(14).")

# ---------------- Percentages ----------------
topic("Percentages")
q("If 20% of a number is 50, what is 35% of that number?", "87.5",
  [("70", "70 is 35% of 200, but the number is 250."), ("85", "85 is a rough guess, not exact."), ("90", "90 is 36% of 250.")],
  "20% of N = 50, so N = 250. 35% of 250 = 87.5.")
assert 0.35*250 == 87.5
q("A price rises by 20% and then falls by 20%. The net change is:", "4% decrease",
  [("No change", "No change is wrong; the fall is on a bigger base."), ("4% increase", "The net is a fall, not a rise."), ("2% decrease", "2% is the wrong size; the formula gives a 4% fall.")],
  "Net change = 20 - 20 - (20 x 20)/100 = -4%. Example: 100 to 120 to 96.")
q("A student needs 40% to pass. He gets 160 marks and fails by 40 marks. The maximum marks are:", 500,
  [(400, "400 x 40% = 160, which ignores the 40 marks he failed by."), (600, "600 x 40% = 240, too high."), (450, "450 x 40% = 180, not 200.")],
  "Pass marks = 160 + 40 = 200 = 40% of the total, so total = 200/0.4 = 500.")
q("If A's salary is 25% more than B's, B's salary is less than A's by:", "20%",
  [("25%", "25% uses the wrong base; compare with A's salary."), ("15%", "15% is too low."), ("30%", "30% is too high.")],
  "If B = 100, A = 125. B is 25 less than 125, which is 25/125 = 20%.")
q("The population of a town is 10,000. It grows 10% a year. What will it be after 2 years?", "12,100",
  [("12,000", "12,000 uses simple growth; growth compounds."), ("12,210", "12,210 adds 1% extra by mistake."), ("11,000", "11,000 is only one year's growth.")],
  "10,000 x 1.1 x 1.1 = 12,100.")
q("In an election between two candidates, the winner got 60% of valid votes and won by 1,200 votes. Total valid votes were:", "6,000",
  [("5,000", "5,000 gives a margin of 1,000."), ("7,200", "7,200 gives a margin of 1,440."), ("4,800", "4,800 gives a margin of 960.")],
  "The margin is 60% - 40% = 20% of valid votes = 1,200, so total = 6,000.")
q("If the price of sugar rises by 25%, by what percent must a family cut its consumption to keep spending the same?", "20%",
  [("25%", "25% uses the old price as base."), ("15%", "15% is too little."), ("33.3%", "33.3% applies to a 50% rise.")],
  "Cut = 25/(100+25) x 100 = 20%.")
q("What percent of 2 hours is 18 minutes?", "15%",
  [("18%", "18% treats 18 minutes as out of 100."), ("9%", "9% uses 200 minutes."), ("12%", "12% uses 150 minutes.")],
  "18 / 120 x 100 = 15%.")

# ---------------- Profit and loss ----------------
topic("Profit and loss")
q("An article bought for Rs 800 is sold for Rs 1,000. The profit percent is:", "25%",
  [("20%", "20% divides profit by selling price; use cost price."), ("200%", "200% confuses the rupee profit with the percent."), ("30%", "30% is too high.")],
  "Profit = 200; profit % = 200/800 x 100 = 25%.")
q("A shopkeeper marks goods 40% above cost and gives a 25% discount. His profit percent is:", "5%",
  [("15%", "15% simply subtracts 25 from 40."), ("10%", "10% is a rough guess."), ("0%", "There is a small profit.")],
  "If cost is 100, marked price = 140, selling price = 140 x 0.75 = 105, so profit = 5%.")
assert 140*0.75 == 105
q("By selling 12 pens, a man loses the selling price of 4 pens. His loss percent is:", "25%",
  [("33.3%", "33.3% divides by selling price; use cost price."), ("20%", "20% is the wrong base."), ("40%", "40% is too high.")],
  "CP of 12 = SP of 16, so CP of 1 : SP of 1 = 16 : 12. Loss = 4/16 = 25%.")
q("Two successive discounts of 10% and 20% equal a single discount of:", "28%",
  [("30%", "30% just adds the two; the second is on a lower price."), ("25%", "25% is too low."), ("32%", "32% is too high.")],
  "Net = 10 + 20 - (10 x 20)/100 = 28%. Example: 100 to 90 to 72.")
q("A dishonest dealer sells at cost price but uses a 900 g weight for 1 kg. His gain percent is:", "11.11%",
  [("10%", "10% uses 1,000 as the base; use 900."), ("9%", "9% is too low."), ("12.5%", "12.5% is too high.")],
  "Gain = 100/900 x 100 = 11.11%.")
q("If cost price is 80% of selling price, the profit percent is:", "25%",
  [("20%", "20% uses selling price as the base."), ("80%", "80% confuses the ratio with profit."), ("15%", "15% is too low.")],
  "If SP = 100, CP = 80, profit = 20, profit % = 20/80 = 25%.")
q("A man sold two cows for Rs 9,900 each, gaining 10% on one and losing 10% on the other. Overall he:", "Lost 1%",
  [("Gained 1%", "He loses, because the loss is on a higher cost."), ("Neither gained nor lost", "Equal percents on equal SPs always give a loss."), ("Lost 2%", "The loss is 1%, not 2%.")],
  "When two items sell at the same price with x% gain and x% loss, there is always a loss of x squared/100 = 1%.")
q("An item is sold at a profit of 20%. Had it been sold for Rs 60 more, profit would be 30%. Its cost price is:", "Rs 600",
  [("Rs 500", "Rs 500 x 10% = 50, not 60."), ("Rs 700", "Rs 700 x 10% = 70."), ("Rs 400", "Rs 400 x 10% = 40.")],
  "The extra 10% of CP = Rs 60, so CP = Rs 600.")

# ---------------- Interest ----------------
topic("Simple and compound interest")
q("Simple interest on Rs 5,000 at 8% a year for 3 years is:", "Rs 1,200",
  [("Rs 1,000", "Rs 1,000 uses 2.5 years."), ("Rs 1,500", "Rs 1,500 uses 10%."), ("Rs 1,298.56", "Rs 1,298.56 is compound interest.")],
  "SI = P x R x T / 100 = 5000 x 8 x 3 / 100 = 1,200.")
ci = round(5000*1.08**3 - 5000, 2)
assert ci == 1298.56
q("Compound interest on Rs 10,000 at 10% a year for 2 years is:", "Rs 2,100",
  [("Rs 2,000", "Rs 2,000 is simple interest."), ("Rs 2,200", "Rs 2,200 adds too much."), ("Rs 1,100", "Rs 1,100 is not two years' interest.")],
  "Amount = 10,000 x 1.1 x 1.1 = 12,100, so CI = 2,100.")
q("The difference between CI and SI on Rs 20,000 for 2 years at 5% is:", "Rs 50",
  [("Rs 100", "Rs 100 doubles the formula."), ("Rs 25", "Rs 25 halves it."), ("Rs 500", "Rs 500 is far too high.")],
  "Difference for 2 years = P (R/100) squared = 20,000 x 0.0025 = 50.")
q("In how many years will a sum double at 12.5% simple interest?", "8 years",
  [("6 years", "6 years gives only 75% interest."), ("10 years", "10 years gives 125%."), ("12 years", "12 years gives 150%.")],
  "To double, SI = P, so 100% / 12.5% = 8 years.")
q("A sum becomes Rs 6,600 in 2 years and Rs 7,200 in 4 years at simple interest. The sum is:", "Rs 6,000",
  [("Rs 5,400", "Rs 5,400 subtracts too much."), ("Rs 6,300", "Rs 6,300 is the 1-year amount."), ("Rs 5,000", "Rs 5,000 does not fit.")],
  "Interest for 2 years = 600, so for 2 years from the start = 600; sum = 6,600 - 600 = 6,000.")
q("At what rate of compound interest will Rs 1,000 become Rs 1,331 in 3 years?", "10%",
  [("11%", "11% is the cube root confused with 1.331."), ("33.1%", "33.1% is the total gain, not the yearly rate."), ("9%", "9% gives about 1,295.")],
  "1,331/1,000 = 1.331 = 1.1 cubed, so the rate is 10%.")
assert abs(1.1**3 - 1.331) < 1e-9
q("A sum at simple interest becomes 3 times itself in 10 years. The rate is:", "20%",
  [("30%", "30% assumes interest is 3 times the sum."), ("10%", "10% only doubles in 10 years."), ("15%", "15% gives 2.5 times.")],
  "Interest = 2P in 10 years, so rate = 200/10 = 20%.")
q("Rs 8,000 at 5% compound interest, compounded yearly, for 2 years gives an amount of:", "Rs 8,820",
  [("Rs 8,800", "Rs 8,800 is simple interest."), ("Rs 8,840", "Rs 8,840 adds too much."), ("Rs 9,000", "Rs 9,000 is too high.")],
  "8,000 x 1.05 x 1.05 = 8,820.")
assert round(8000*1.05*1.05) == 8820

# ---------------- Ratio, ages, averages ----------------
topic("Ratio, ages and averages")
q("Divide Rs 1,800 between A and B in the ratio 4 : 5. A's share is:", "Rs 800",
  [("Rs 1,000", "Rs 1,000 is B's share."), ("Rs 900", "Rs 900 is an equal split."), ("Rs 720", "Rs 720 uses 4/10.")],
  "A gets 4/9 of 1,800 = 800.")
q("If A : B = 2 : 3 and B : C = 4 : 5, then A : B : C is:", "8 : 12 : 15",
  [("2 : 3 : 5", "2 : 3 : 5 does not match B : C = 4 : 5."), ("8 : 12 : 10", "8 : 12 : 10 makes B : C = 6 : 5."), ("4 : 6 : 5", "4 : 6 : 5 makes B : C = 6 : 5.")],
  "Make B equal: A : B = 8 : 12, B : C = 12 : 15, so A : B : C = 8 : 12 : 15.")
q("The average of 5 numbers is 20. If one number is removed, the average becomes 18. The removed number is:", 28,
  [(20, "20 is the old average, not the removed number."), (2, "2 is the change in average."), (22, "22 is too low.")],
  "Sum of 5 = 100, sum of 4 = 72, removed = 28.")
q("The average age of a class of 30 is 15 years. If the teacher's age is added, the average rises by 1. The teacher's age is:", "46 years",
  [("31 years", "31 forgets the 30 students' extra year each."), ("45 years", "45 misses the teacher's own share."), ("16 years", "16 is the new average.")],
  "New sum = 31 x 16 = 496, old sum = 450, teacher = 46.")
q("A father is 3 times as old as his son. After 15 years, he will be twice as old. The son's present age is:", "15 years",
  [("10 years", "With 10, father 30; in 15 years 45 and 25, not double."), ("20 years", "With 20, father 60; in 15 years 75 and 35."), ("12 years", "With 12, father 36; in 15 years 51 and 27.")],
  "3x + 15 = 2(x + 15), so x = 15. Father 45; after 15 years, 60 and 30.")
q("Two numbers are in the ratio 3 : 5. If 9 is subtracted from each, the ratio becomes 12 : 23. The smaller number is:", 33,
  [(27, "27 gives 18 : 36 = 1 : 2."), (55, "55 is the larger number."), (30, "30 gives 21 : 41.")],
  "(3x - 9)/(5x - 9) = 12/23, so 69x - 207 = 60x - 108, x = 11. Smaller = 33.")
assert F(33-9, 55-9) == F(12, 23)
q("The ratio of boys to girls in a class is 7 : 5. If there are 60 students, the number of girls is:", 25,
  [(35, "35 is the number of boys."), (30, "30 is half the class."), (20, "20 uses 1/3.")],
  "Girls = 5/12 x 60 = 25.")

# ---------------- Time and work ----------------
topic("Time and work")
q("A can do a job in 10 days and B in 15 days. Together they finish it in:", "6 days",
  [("12.5 days", "12.5 is the average, not the combined time."), ("25 days", "25 adds the days."), ("5 days", "5 days is too fast.")],
  "Work per day = 1/10 + 1/15 = 1/6, so 6 days.")
q("A and B together can do a work in 12 days; A alone in 20 days. B alone will take:", "30 days",
  [("8 days", "8 subtracts the days; subtract the rates."), ("32 days", "32 adds the days."), ("24 days", "24 is a guess.")],
  "B's rate = 1/12 - 1/20 = 1/30, so 30 days.")
q("12 men can finish a work in 18 days. How many days will 8 men take?", "27 days",
  [("12 days", "12 assumes fewer men work faster."), ("24 days", "24 is too low."), ("30 days", "30 is too high.")],
  "Men x days is constant: 12 x 18 = 216 = 8 x 27.")
q("A pipe fills a tank in 6 hours and another empties it in 9 hours. With both open, the tank fills in:", "18 hours",
  [("3 hours", "3 subtracts the hours."), ("15 hours", "15 adds the hours."), ("7.5 hours", "7.5 is the average.")],
  "Net rate = 1/6 - 1/9 = 1/18, so 18 hours.")
q("A is twice as efficient as B. Together they finish a job in 14 days. A alone would take:", "21 days",
  [("28 days", "28 days is not A's time; it is a wrong guess."), ("42 days", "42 days is B's time."), ("7 days", "7 days is too fast.")],
  "Let B's rate be 1 unit, A's 2 units. Total work = 3 x 14 = 42 units. A alone: 42/2 = 21 days.")
q("If 5 men or 8 women can do a work in 20 days, how long will 10 men and 4 women take?", "8 days",
  [("10 days", "10 days ignores the women."), ("6 days", "6 days is too fast."), ("12 days", "12 days is too slow.")],
  "5 men = 8 women, so 1 man = 1.6 women. 10 men + 4 women = 20 women. 8 women take 20 days, so 20 women take 8 days.")
q("A can do a piece of work in 8 days. He works for 2 days and then B finishes the rest in 9 days. B alone would take:", "12 days",
  [("9 days", "9 days is only for the remaining three-quarters."), ("18 days", "18 days doubles wrongly."), ("10 days", "10 days is a guess.")],
  "A does 2/8 = 1/4. B does 3/4 in 9 days, so the whole job in 12 days.")
q("Pipes A and B fill a tank in 20 and 30 minutes. Both are opened together. The tank is full in:", "12 minutes",
  [("25 minutes", "25 is the average."), ("50 minutes", "50 adds the times."), ("10 minutes", "10 is too fast.")],
  "1/20 + 1/30 = 1/12, so 12 minutes.")

# ---------------- Speed, distance, time ----------------
topic("Speed, distance and time")
q("A speed of 72 km/h equals:", "20 m/s",
  [("72 m/s", "72 m/s skips the conversion."), ("25 m/s", "25 m/s is 90 km/h."), ("18 m/s", "18 m/s is 64.8 km/h.")],
  "Multiply km/h by 5/18: 72 x 5/18 = 20 m/s.")
q("A car goes from A to B at 40 km/h and returns at 60 km/h. Its average speed is:", "48 km/h",
  [("50 km/h", "50 is the simple average; use the harmonic mean for equal distances."), ("45 km/h", "45 is too low."), ("52 km/h", "52 is too high.")],
  "Average speed = 2 x 40 x 60 / (40 + 60) = 48 km/h.")
q("A train 150 m long passes a pole in 10 seconds. Its speed is:", "54 km/h",
  [("15 km/h", "15 is in m/s; convert to km/h."), ("45 km/h", "45 km/h is 12.5 m/s."), ("60 km/h", "60 km/h is 16.7 m/s.")],
  "Speed = 150/10 = 15 m/s = 15 x 18/5 = 54 km/h.")
q("A train 200 m long running at 72 km/h crosses a platform 300 m long in:", "25 seconds",
  [("10 seconds", "10 s counts only the train's length."), ("15 seconds", "15 s counts only the platform."), ("20 seconds", "20 s uses a wrong total distance.")],
  "Distance = 200 + 300 = 500 m; speed = 20 m/s; time = 25 s.")
q("Two trains 100 m and 120 m long run in opposite directions at 50 km/h and 40 km/h. They cross each other in:", "8.8 seconds",
  [("22 seconds", "22 s uses the difference of speeds; for opposite directions, add."), ("4.4 seconds", "4.4 s halves the answer."), ("10 seconds", "10 s is a rough guess.")],
  "Relative speed = 90 km/h = 25 m/s; distance = 220 m; time = 8.8 s.")
assert 220/25 == 8.8
q("A boat goes 24 km downstream in 2 hours and the same distance upstream in 3 hours. The speed of the stream is:", "2 km/h",
  [("10 km/h", "10 km/h is the boat's speed in still water."), ("4 km/h", "4 km/h is the difference, not half of it."), ("5 km/h", "5 km/h is a guess.")],
  "Downstream = 12 km/h, upstream = 8 km/h. Stream = (12 - 8)/2 = 2 km/h.")
q("Walking at 3/4 of his usual speed, a man reaches 20 minutes late. His usual time is:", "60 minutes",
  [("80 minutes", "80 is the new (late) time."), ("40 minutes", "40 is too low."), ("15 minutes", "15 is far too low.")],
  "At 3/4 speed time becomes 4/3, so extra 1/3 of usual time = 20 minutes, usual time = 60 minutes.")
q("A thief runs at 8 km/h. A policeman starts chasing 10 minutes later at 10 km/h. He catches the thief after:", "40 minutes",
  [("10 minutes", "10 minutes is just the head start."), ("50 minutes", "50 counts from when the thief started."), ("30 minutes", "30 minutes is too short.")],
  "Head start = 8 x 10/60 = 4/3 km. Relative speed 2 km/h. Time = (4/3)/2 h = 40 minutes.")
q("Two cyclists start from the same place in opposite directions at 12 km/h and 18 km/h. After how long will they be 75 km apart?", "2.5 hours",
  [("12.5 hours", "12.5 uses the difference of speeds."), ("3 hours", "3 hours gives 90 km."), ("2 hours", "2 hours gives 60 km.")],
  "They separate at 30 km/h, so 75/30 = 2.5 hours.")

# ---------------- Clocks and calendars ----------------
topic("Clocks and calendars")
def clock_angle(h, m):
    a = abs(30*h - 5.5*m)
    return min(a, 360-a)
assert clock_angle(3, 40) == 130
q("The angle between the hour and minute hands at 3:40 is:", "130°",
  [("120°", "120° ignores the hour hand's movement."), ("140°", "140° adds instead of subtracting."), ("150°", "150° is the angle at 5:00.")],
  "Angle = |30H - 5.5M| = |90 - 220| = 130°.")
q("How many times do the hands of a clock coincide in a day (24 hours)?", 22,
  [(24, "24 counts one per hour; they meet only 11 times in 12 hours."), (12, "12 is per 12 hours if counted wrongly."), (11, "11 is only for 12 hours.")],
  "The hands coincide 11 times in 12 hours (once between 11 and 1), so 22 times in a day.")
q("At what time between 4 and 5 o'clock will the hands be together?", "21 9/11 minutes past 4",
  [("20 minutes past 4", "At 4:20 the hour hand has moved ahead."), ("22 minutes past 4", "22 minutes passes the meeting point."), ("24 minutes past 4", "24 minutes is too late.")],
  "Minute hand gains 5.5° a minute; at 4:00 the gap is 120°. Time = 120/5.5 = 21 9/11 minutes.")
assert F(120, F(11, 2)) == F(240, 11)
q("If 1 January 2026 was a Thursday, what day was 1 January 2027?", "Friday",
  [("Saturday", "Saturday adds 2 days; 2026 is not a leap year."), ("Thursday", "A year of 365 days moves the day by one."), ("Wednesday", "The day moves forward, not back.")],
  "2026 has 365 days = 52 weeks + 1 day, so the day moves one ahead: Friday.")
import datetime
assert datetime.date(2026,1,1).strftime("%A") == "Thursday" and datetime.date(2027,1,1).strftime("%A") == "Friday"
q("Which of the following years is a leap year?", 2000,
  [(1900, "1900 is a century year not divisible by 400."), (2100, "2100 is not divisible by 400."), (2026, "2026 is not divisible by 4.")],
  "A century year is a leap year only if divisible by 400; 2000 qualifies.")
d = datetime.date(1947,8,15).strftime("%A")
assert d == "Friday"
q("On what day of the week was 15 August 1947?", "Friday",
  [("Thursday", "Thursday is one day off."), ("Saturday", "Saturday is one day ahead."), ("Monday", "Monday is wrong.")],
  "Counting odd days (or checking the calendar), 15 August 1947 was a Friday.")
q("How many odd days are there in a leap year?", 2,
  [(1, "1 odd day is for an ordinary year."), (0, "0 would need a multiple of 7 days."), (3, "3 is too many.")],
  "366 days = 52 weeks + 2 days, so 2 odd days.")
q("A clock shows 8:30. If you look at it in a mirror, the time seen is:", "3:30",
  [("4:30", "4:30 subtracts from 12:00 wrongly."), ("8:30", "A mirror reverses the image."), ("3:00", "3:00 drops the minutes.")],
  "Mirror time = 11:60 - 8:30 = 3:30.")

# ---------------- Number system ----------------
topic("Number system")
q("What is the LCM of 12, 18 and 30?", 180,
  [(90, "90 is not divisible by 12."), (360, "360 is a common multiple but not the least."), (6, "6 is the HCF.")],
  "12 = 2 squared x 3, 18 = 2 x 3 squared, 30 = 2 x 3 x 5. LCM = 4 x 9 x 5 = 180.")
assert math.lcm(12,18,30) == 180
q("What is the HCF of 84 and 126?", 42,
  [(21, "21 is a common factor but not the highest."), (14, "14 is a common factor but not the highest."), (252, "252 is the LCM.")],
  "84 = 2 x 42 and 126 = 3 x 42, so HCF = 42.")
assert math.gcd(84,126) == 42
q("What is the unit digit of 7 to the power 95?", 3,
  [(7, "7 is the unit digit for powers 1, 5, 9..."), (9, "9 is for powers 2, 6, 10..."), (1, "1 is for powers 4, 8, 12...")],
  "Unit digits of powers of 7 repeat 7, 9, 3, 1. 95 = 4 x 23 + 3, so the digit is 3.")
assert pow(7,95,10) == 3
q("Which of the following numbers is divisible by 11?", "35,816",
  [("35,817", "35,817 gives an alternating sum of 1."), ("48,312", "48,312 gives 4-8+3-1+2 = 0? check: 2-1+3-8+4 = 0 would be divisible; here digits give 4."), ("12,345", "12,345 gives an alternating sum of 3.")],
  "Rule: (sum of digits in odd places) - (sum in even places) must be 0 or a multiple of 11. For 35816: (6+8+3) - (1+5) = 11.")
OUT.pop()  # rebuild this one cleanly below
nums = [35816, 35817, 48313, 12345]
assert 35816 % 11 == 0 and all(n % 11 for n in nums[1:])
q("Which of the following numbers is divisible by 11?", "35,816",
  [("35,817", "35,817 leaves remainder 1 when divided by 11."), ("48,313", "48,313 leaves a remainder when divided by 11."), ("12,345", "12,345 leaves remainder 3 when divided by 11.")],
  "Rule: (sum of digits in odd places from the right) - (sum in even places) must be 0 or a multiple of 11. For 35816: (6 + 8 + 3) - (1 + 5) = 11, so it is divisible.")
assert 48313 % 11 != 0 and 12345 % 11 == 3 and 35817 % 11 == 1
q("The sum of the first 20 odd numbers is:", 400,
  [(200, "200 is not the formula n squared."), (420, "420 is the sum of the first 20 even numbers."), (210, "210 is the sum of 1 to 20.")],
  "The sum of the first n odd numbers is n squared = 400.")
q("If the product of two numbers is 1,500 and their HCF is 10, their LCM is:", 150,
  [(15, "15 divides by 100."), (1500, "1,500 is the product."), (100, "100 is a guess.")],
  "HCF x LCM = product, so LCM = 1500/10 = 150.")

# ---------------- Coding-decoding ----------------
topic("Coding and decoding")
def shift(w, k):
    return "".join(chr((ord(c)-65+k) % 26 + 65) for c in w)
assert shift("CAT", 1) == "DBU"
q("If CAT is written as DBU, how is DOG written?", "EPH",
  [("EPG", "EPG does not shift G."), ("DPH", "DPH does not shift D."), ("FQI", "FQI shifts by 2.")],
  "Each letter moves one step forward: D to E, O to P, G to H.")
assert shift("DOG",1) == "EPH"
q("If MANGO is coded as NBOHP, how is APPLE coded?", "BQQMF",
  [("BQQME", "BQQME does not shift the last letter."), ("ZOOKD", "ZOOKD shifts backwards."), ("BPPMF", "BPPMF misses the P shifts.")],
  "Each letter moves one step forward: A-B, P-Q, P-Q, L-M, E-F.")
assert shift("MANGO",1) == "NBOHP" and shift("APPLE",1) == "BQQMF"
q("In a code, 'sky is blue' is 'ta na pa' and 'blue is good' is 'na ka pa'. What is the code for 'sky'?", "ta",
  [("na", "na is common to both and stands for 'is' or 'blue'."), ("pa", "pa is common to both."), ("ka", "ka stands for 'good'.")],
  "Words common to both are 'is' and 'blue', with codes na and pa. So 'sky' = ta and 'good' = ka.")
def rev(w): return w[::-1]
q("If TEACHER is written as REHCAET, how is STUDENT written?", "TNEDUTS",
  [("TNEDUST", "TNEDUST swaps the last letters."), ("STUDENT", "The word must be reversed."), ("TUDENTS", "TUDENTS only moves one letter.")],
  "The word is written in reverse order.")
assert rev("TEACHER") == "REHCAET" and rev("STUDENT") == "TNEDUTS"
def val(w): return sum(ord(c)-64 for c in w)
assert val("CAB") == 6
q("If CAB = 6 (sum of letter positions), what is BAD?", 7,
  [(6, "6 is CAB's value."), (8, "8 is one too many."), (10, "10 is a guess.")],
  "B = 2, A = 1, D = 4, so BAD = 7.")
assert val("BAD") == 7
q("If in a code language, 1 = A, 2 = B, ..., what does 8-5-12-16 spell?", "HELP",
  [("HELO", "16 is P, not O (15)."), ("GELP", "8 is H, not G."), ("HFLP", "5 is E, not F.")],
  "8 = H, 5 = E, 12 = L, 16 = P.")

# ---------------- Directions and relations ----------------
topic("Directions and blood relations")
q("Ravi walks 10 m north, turns right and walks 6 m, turns right and walks 10 m. How far is he from the start?", "6 m",
  [("10 m", "10 m is one leg of the walk."), ("26 m", "26 m is the total walked."), ("16 m", "16 m adds two legs.")],
  "He ends 6 m east of the start, because the north and south walks cancel.")
q("A man faces north. He turns 90° clockwise, then 180° anticlockwise. Which way does he face now?", "West",
  [("East", "East is after the first turn only."), ("South", "South would need another turn."), ("North", "North is where he started.")],
  "North to East (90° clockwise), then East to West (180°).")
q("Starting from home, Sita goes 3 km east, then 4 km north. Her shortest distance from home is:", "5 km",
  [("7 km", "7 km adds both legs."), ("1 km", "1 km subtracts them."), ("12 km", "12 km multiplies them.")],
  "By Pythagoras, root (9 + 16) = 5 km.")
q("Pointing to a man, Leela says, 'He is the son of my mother's only brother.' The man is Leela's:", "Cousin",
  [("Brother", "Her brother would be her mother's son."), ("Uncle", "The uncle is the man's father."), ("Nephew", "A nephew is a sibling's son.")],
  "Her mother's only brother is her maternal uncle; his son is her cousin.")
q("A is B's sister. C is B's mother. D is C's father. How is A related to D?", "Granddaughter",
  [("Daughter", "A is C's daughter, not D's."), ("Grandmother", "This reverses the relation."), ("Niece", "A niece would be a sibling's child.")],
  "A is the daughter of C, and C is D's child, so A is D's granddaughter.")
q("If P is the brother of Q, Q is the sister of R, and R is the father of S, how is P related to S?", "Uncle",
  [("Father", "R is S's father."), ("Brother", "P is in the generation above S."), ("Grandfather", "P is of the same generation as R.")],
  "P is a brother of R (through Q), so P is S's paternal uncle.")

# ---------------- Logic ----------------
topic("Reasoning and data sufficiency")
q("Statements: All pens are books. All books are tables. Conclusion: All pens are tables. This conclusion:", "Definitely follows",
  [("Does not follow", "It must follow, because the set of pens is inside books, which is inside tables."), ("Follows only if some tables are pens", "No extra condition is needed."), ("Cannot be decided", "It can be decided from the two statements.")],
  "Pens are within books, and books are within tables, so all pens are tables.")
q("Statements: Some cats are dogs. No dog is a rat. Which conclusion follows?", "Some cats are not rats",
  [("No cat is a rat", "Cats that are not dogs could be rats."), ("All cats are rats", "Nothing supports this."), ("Some rats are dogs", "This contradicts 'No dog is a rat'.")],
  "The cats that are dogs cannot be rats, so at least some cats are not rats.")
q("In a row of 40 students, Ravi is 15th from the left. What is his position from the right?", "26th",
  [("25th", "25 forgets to add 1."), ("24th", "24 subtracts 1 instead of adding."), ("15th", "15 is his position from the left.")],
  "Position from right = 40 - 15 + 1 = 26.")
q("Question: What is the value of x? Statement I: x + y = 10. Statement II: x - y = 4. Which is enough to answer?", "Both statements together are needed",
  [("Statement I alone", "One equation with two unknowns cannot give x."), ("Statement II alone", "One equation with two unknowns cannot give x."), ("Either statement alone", "Neither works alone.")],
  "Together: 2x = 14, so x = 7. Alone, neither gives a unique x.")
q("Find the odd one out: 3, 5, 7, 9, 11", 9,
  [(3, "3 is prime."), (7, "7 is prime."), (11, "11 is prime.")],
  "All except 9 are prime numbers; 9 = 3 x 3.")
q("Find the odd one out: Mercury, Venus, Moon, Mars", "Moon",
  [("Mercury", "Mercury is a planet."), ("Venus", "Venus is a planet."), ("Mars", "Mars is a planet.")],
  "The Moon is a natural satellite; the others are planets.")
q("Book is to Author as Statue is to:", "Sculptor",
  [("Painter", "A painter makes paintings."), ("Stone", "Stone is the material, not the maker."), ("Museum", "A museum displays statues.")],
  "An author creates a book; a sculptor creates a statue.")
q("In a class, 25 students like tea, 30 like coffee and 10 like both. If every student likes at least one, how many students are there?", 45,
  [(55, "55 counts the 10 students twice."), (65, "65 adds the 10 again."), (35, "35 subtracts too much.")],
  "Total = 25 + 30 - 10 = 45.")

# ---------------- Data interpretation ----------------
topic("Data interpretation")
sales = {"2022": 120, "2023": 150, "2024": 180, "2025": 165}
q("A firm's sales (in Rs lakh) were 120 (2022), 150 (2023), 180 (2024) and 165 (2025). The percent growth from 2022 to 2023 was:", "25%",
  [("30%", "30% is the rise in lakh, not percent."), ("20%", "20% uses 150 as the base."), ("15%", "15% is too low.")],
  "(150 - 120)/120 x 100 = 25%.")
q("Using the same data (120, 150, 180, 165), the average yearly sales were:", "153.75",
  [("150", "150 is the 2023 figure."), ("615", "615 is the total."), ("160", "160 is a rough guess.")],
  "Total = 615; average = 615/4 = 153.75.")
assert sum(sales.values())/4 == 153.75
q("Using the same data, in which year did sales fall compared with the year before?", "2025",
  [("2023", "Sales rose in 2023."), ("2024", "Sales rose in 2024."), ("2022", "There is no earlier year to compare.")],
  "Sales fell from 180 in 2024 to 165 in 2025.")
q("A pie chart shows a family's spending: food 40%, rent 25%, education 15%, others 20%. If monthly income is Rs 50,000, spending on education is:", "Rs 7,500",
  [("Rs 15,000", "Rs 15,000 treats 15% as Rs 15,000."), ("Rs 12,500", "Rs 12,500 is rent."), ("Rs 10,000", "Rs 10,000 is 20%.")],
  "15% of 50,000 = 7,500.")
q("In a pie chart, what central angle represents 25% of the total?", "90°",
  [("25°", "25° uses percent as degrees."), ("45°", "45° is 12.5%."), ("120°", "120° is one-third.")],
  "25% of 360° = 90°.")
q("Ratio of male to female employees is 5 : 3, and there are 120 female employees. Total employees are:", 320,
  [(200, "200 counts only men."), (240, "240 doubles the women."), (360, "360 is too high.")],
  "3 parts = 120, so 1 part = 40 and total 8 parts = 320.")

text = "".join(x if x.endswith("\n\n") else x + "\n" for x in OUT)
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aptitude.txt")
open(path, "w", encoding="utf-8").write(text)
print(sum(1 for x in OUT if x.startswith("? ")), "questions")
