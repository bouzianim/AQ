import streamlit as st
import hashlib
from datetime import datetime
import pandas as pd

# ============= HELPER: ENERGY TABLE GENERATION =============
def reduce_to_single(n):
    """Reduce number to single digit, preserving Master Numbers 11, 22, 33."""
    if n in (11, 22, 33):
        return n
    while n > 9:
        n = sum(int(d) for d in str(n))
    return n

def generate_energy_markdown_table(
    team1_name, core1, soul1, outer1, creativity1, score1,
    team2_name, core2, soul2, outer2, creativity2, score2,
    day_vib, time_vib
):
    # Team 1 totals
    cso1_total = core1 + soul1 + outer1
    cso1_reduced = reduce_to_single(cso1_total)

    cs1_total = core1 + soul1
    cs1_reduced = reduce_to_single(cs1_total)

    # Team 2 totals
    cso2_total = core2 + soul2 + outer2
    cso2_reduced = reduce_to_single(cso2_total)

    cs2_total = core2 + soul2
    cs2_reduced = reduce_to_single(cs2_total)

    # Day + Time (same for both)
    dt_total = day_vib + time_vib
    dt_reduced = reduce_to_single(dt_total)

    # Other Observations
    obs1_total = dt_reduced + cso1_reduced
    obs1_reduced = reduce_to_single(obs1_total)

    obs2_total = dt_reduced + cso2_reduced
    obs2_reduced = reduce_to_single(obs2_total)

    def format_result(total, reduced):
        if total == reduced:
            return f"**{total}**"
        else:
            return f"**{total} → {reduced}**"

    cso1_str = f"{core1} + {soul1} + {outer1} = {format_result(cso1_total, cso1_reduced)}"
    cso2_str = f"{core2} + {soul2} + {outer2} = {format_result(cso2_total, cso2_reduced)}"

    dt_str = f"**Day {day_vib} + Time {time_vib} = {format_result(dt_total, dt_reduced)}**"

    cs1_str = f"{core1} + {soul1} = {format_result(cs1_total, cs1_reduced)}"
    cs2_str = f"{core2} + {soul2} = {format_result(cs2_total, cs2_reduced)}"

    # Other Observations: only show reduction if needed
    obs1_final = f"**{obs1_total} → {obs1_reduced}**" if obs1_total != obs1_reduced else f"**{obs1_total}**"
    obs2_final = f"**{obs2_total} → {obs2_reduced}**" if obs2_total != obs2_reduced else f"**{obs2_total}**"

    obs1_str = f"{dt_reduced} + {cso1_reduced} = {obs1_final}"
    obs2_str = f"{dt_reduced} + {cso2_reduced} = {obs2_final}"

    # Format Creativity & Final Score
    creat1_str = f"**{creativity1:.3f}**"
    creat2_str = f"**{creativity2:.3f}**"
    score1_str = f"**{score1:.3f}**"
    score2_str = f"**{score2:.3f}**"

    markdown_table = f"""| Step                    | Team 1: {team1_name}           | Team 2: {team2_name}            |
| ----------------------- | --------------------------- | --------------------------- |
| **Core + Soul + Outer** | {cso1_str}     | {cso2_str}      |
| **Day + Time**          | {dt_str} | {dt_str} |
| **Core + Soul**         | {cs1_str}         | {cs2_str}          |
| **Other Observations**  | {obs1_str}          | {obs2_str}               |
| **Creativity**          | {creat1_str}         | {creat2_str}          |
| **Final Score**         | {score1_str}         | {score2_str}          |"""

    return markdown_table

# ============= ADVANCED NUMEROLOGY ANALYZER CLASS =============
class AdvancedNumerologyAnalyzer:
    def __init__(self):
        self.trait_map = {
            1: {'A': 0.90, 'D': 0.20, 'C': 0.20, 'S': 0.30, 'T': 0.10, 'P': 0.20},
            2: {'A': 0.30, 'D': 0.70, 'C': 0.40, 'S': 0.20, 'T': 0.80, 'P': 0.30},
            3: {'A': 0.70, 'D': 0.30, 'C': 0.80, 'S': 0.50, 'T': 0.60, 'P': 0.40},
            4: {'A': 0.30, 'D': 0.80, 'C': 0.30, 'S': 0.20, 'T': 0.60, 'P': 0.50},
            5: {'A': 0.70, 'D': 0.20, 'C': 0.60, 'S': 0.90, 'T': 0.30, 'P': 0.30},
            6: {'A': 0.50, 'D': 0.60, 'C': 0.60, 'S': 0.40, 'T': 0.80, 'P': 0.60},
            7: {'A': 0.40, 'D': 0.60, 'C': 0.70, 'S': 0.30, 'T': 0.40, 'P': 0.30},
            8: {'A': 0.80, 'D': 0.50, 'C': 0.40, 'S': 0.40, 'T': 0.50, 'P': 0.90},
            9: {'A': 0.60, 'D': 0.50, 'C': 0.70, 'S': 0.50, 'T': 0.70, 'P': 0.60},
            11: {'A': 0.60, 'D': 0.40, 'C': 0.90, 'S': 0.60, 'T': 0.70, 'P': 0.50},
            22: {'A': 0.70, 'D': 0.60, 'C': 0.80, 'S': 0.50, 'T': 0.80, 'P': 0.80}
        }
        self.day_tendencies = {
            1: 0.85, 2: 0.40, 3: 0.75, 4: 0.30, 5: 0.80,
            6: 0.60, 7: 0.35, 8: 0.80, 9: 0.70
        }
        self.number_meanings = {
            1: {"en": "Leadership, independence, winning drive", "ar": "القيادة، الاستقلالية، دافع الفوز"},
            2: {"en": "Balance, cooperation, teamwork", "ar": "التوازن، التعاون، العمل الجماعي"},
            3: {"en": "Creativity, joy, entertaining play", "ar": "الإبداع، الفرح، اللعب الممتع"},
            4: {"en": "Organization, discipline, defensive stability", "ar": "التنظيم، الانضباط، الثبات الدفاعي"},
            5: {"en": "Speed, change, surprises, unpredictability", "ar": "السرعة، التغيير، المفاجآت، عدم القابلية للتنبؤ"},
            6: {"en": "Harmony, responsibility, balance", "ar": "الانسجام، المسؤولية، التوازن"},
            7: {"en": "Analysis, tactics, careful play", "ar": "التحليل، التكتيك، اللعب الحذر"},
            8: {"en": "Power, ambition, physical dominance", "ar": "القوة، الطموح، السيطرة البدنية"},
            9: {"en": "Completion, fighting spirit, determination", "ar": "الإنجاز، الروح القتالية، الإصرار"},
            11: {"en": "Intuition, inspiration, special brilliance (Master)", "ar": "الحدس، الإلهام، الإشراقة الخاصة (ماستر)"},
            22: {"en": "Master Builder, great achievement potential", "ar": "البناء العظيم، إمكانية الإنجاز الكبير"}
        }

    def get_detailed_number_analysis(self, number, position):
        core_analysis = {
            1: {"ar": "طاقة قيادية فردية. الفريق يعتمد على نجم أو نهج تكتيكي واحد. قد يكون أنانياً.",
                "en": "Individual leadership energy. Team relies on star or single tactical approach. Can be selfish."},
            2: {"ar": "طاقة جماعية، تعاونية. القوة تأتي من اللعب الجماعي لا الأفراد.",
                "en": "Collective, cooperative energy. Strength comes from teamwork not individuals."},
            3: {"ar": "طاقة إبداع وحركة. فريق هجومي مرن ومبدع.",
                "en": "Creative and movement energy. Flexible, creative attacking team."},
            4: {"ar": "طاقة تنظيم وانضباط. بناء على العمل الجاد أكثر من الإبداع. قد يسبب بطء.",
                "en": "Organization and discipline. Built on hard work more than creativity. Can cause slowness."},
            5: {"ar": "طاقة سرعة وتكيف. أسلوب سريع مع تغييرات مستمرة.",
                "en": "Speed and adaptability. Fast style with constant changes."},
            6: {"ar": "طاقة مسؤولية وانسجام وتوازن. فريق عائلي.",
                "en": "Responsibility, harmony and balance. Family-like team."},
            7: {"ar": "طاقة حكمة وتكتيك. منهج تحليلي وحذر.",
                "en": "Wisdom and tactics. Analytical and cautious approach."},
            8: {"ar": "طاقة قوة وطموح. فريق بدني قوي، لعب مادي وواقعي.",
                "en": "Power and ambition. Physically strong team, material realistic play."},
            9: {"ar": "طاقة إنجاز وروح قتالية. إصرار للنهاية.",
                "en": "Completion and fighting spirit. Determination to the end."},
            10: {"ar": "بداية جديدة وقوة فردية (1+0=1). طاقة قيادية، لكن قد تكون أنانية.",
                 "en": "New beginning and individual power (1+0=1). Leadership energy, but can be selfish."},
            11: {"ar": "ماستر نمبر - طاقة إلهام وحدس قوي. إشراقة خاصة وقوة روحية.",
                 "en": "Master Number - Inspiration and strong intuition. Special brilliance and spiritual power."},
            15: {"ar": "15 (1+5=6) → مسؤولية وانسجام، لكن فيه جاذبية وإبداع مع احتمال تشتت.",
                 "en": "15 (1+5=6) → Responsibility and harmony, but with attraction and creativity plus possible distraction."},
            22: {"ar": "ماستر نمبر - البناء العظيم. دافع ضخم لتحقيق شيء كبير. الطاقة ثقيلة.",
                 "en": "Master Number - Master Builder. Huge drive to achieve something great. Heavy energy."}
        }
        soul_analysis = {
            1: {"ar": "دافع داخلي للفوز والقيادة. يريد أن يكون رقم واحد.",
                "en": "Inner drive to win and lead. Wants to be number one."},
            2: {"ar": "دافع للتعاون والانسجام. يقدر العمل الجماعي.",
                "en": "Drive for cooperation and harmony. Values teamwork."},
            3: {"ar": "دافع للفرح والإبداع واللعب الممتع. الروح تبحث عن التعبير والحرية.",
                "en": "Drive for joy, creativity and fun play. Soul seeks expression and freedom."},
            4: {"ar": "دافع للنظام والانضباط والاستقرار.",
                "en": "Drive for order, discipline and stability."},
            5: {"ar": "روح داخلية سريعة ومفاجئة. دافع للحرية والمغامرة.",
                "en": "Fast inner spirit with surprises. Drive for freedom and adventure."},
            6: {"ar": "دافع للتوازن والمسؤولية والانسجام.",
                "en": "Drive for balance, responsibility and harmony."},
            7: {"ar": "دافع تحليلي، تكتيكي، تركيز عالٍ.",
                "en": "Analytical drive, tactical, high focus."},
            8: {"ar": "دافع للنجاح والإنجاز المادي. مدفوع بالقوة.",
                "en": "Drive for success and material achievement. Driven by power."},
            9: {"ar": "دافع للإنجاز الكامل والشمولية.",
                "en": "Drive for complete achievement and totality."},
            11: {"ar": "ماستر نمبر - دافع إلهامي قوي. مدفوع روحياً. قد يخلق توتر داخلي.",
                 "en": "Master Number - Strong inspirational drive. Spiritually motivated. Can create internal tension."},
            22: {"ar": "ماستر نمبر - دافع ضخم لبناء شيء عظيم. طموح كبير.",
                 "en": "Master Number - Huge drive to build something great. Big ambition."}
        }
        outer_analysis = {
            1: {"ar": "يظهر بهجوم مباشر ورغبة واضحة في الفوز. أسلوب فردي قيادي.",
                "en": "Shows direct attack and clear desire to win. Individual leadership style."},
            2: {"ar": "يظهر بصورة جماعية. يعتمد على التعاون والتوازن.",
                "en": "Shows collective image. Relies on cooperation and balance."},
            3: {"ar": "يظهر بإبداع وحيوية وخفة. يعطي صورة ممتعة. لعب سريع وحر.",
                "en": "Shows creativity, vitality and lightness. Gives entertaining image. Fast free play."},
            4: {"ar": "يظهر منظم ودفاعي. أسلوب مهيكل منضبط.",
                "en": "Shows organized and defensive. Structured disciplined style."},
            5: {"ar": "يظهر بسرعة ومفاجآت. لعب متقلب وسريع.",
                "en": "Shows speed and surprises. Changeable fast play."},
            6: {"ar": "يظهر بتوازن ومسؤولية. تركيز متساوٍ على الهجوم والدفاع.",
                "en": "Shows balance and responsibility. Equal focus on attack and defense."},
            7: {"ar": "يظهر أسلوب تحليلي وتكتيكي. حركات محسوبة.",
                "en": "Shows analytical tactical style. Calculated moves."},
            8: {"ar": "يظهر أسلوب قوي بدني مسيطر. فرض القوة.",
                "en": "Shows powerful physical dominating style. Imposing force."},
            9: {"ar": "يظهر أسلوب شامل ومتكامل. يغطي كل الجوانب.",
                "en": "Shows complete comprehensive style. Covers all aspects."},
            11: {"ar": "ماستر نمبر - يظهر بأسلوب حدسي ملهم. لحظات عبقرية غير متوقعة.",
                 "en": "Master Number - Shows intuitive inspired style. Unpredictable genius moments."},
            22: {"ar": "ماستر نمبر - يظهر أسلوب متقن أسطوري. مستوى أداء عالٍ جداً.",
                 "en": "Master Number - Shows masterful legendary style. Very high performance level."}
        }
        if position == 'core':
            return core_analysis.get(number, {"ar": "غير معروف", "en": "Unknown"})
        elif position == 'soul':
            return soul_analysis.get(number, {"ar": "غير معروف", "en": "Unknown"})
        elif position == 'outer':
            return outer_analysis.get(number, {"ar": "غير معروف", "en": "Unknown"})
        return {"ar": "غير معروف", "en": "Unknown"}

    def analyze_alignment_with_cosmic(self, team_nums, day_vib, time_vib):
        def reduce(n):
            if n in [11, 22, 33]:
                return n
            while n > 9:
                n = sum(int(d) for d in str(n))
            return n
        core, soul, outer = team_nums
        core = reduce(core)
        soul = reduce(soul)
        outer = reduce(outer)
        alignment_quality = {
            'matches': [],
            'conflicts': [],
            'score': 0
        }
        if soul == time_vib:
            alignment_quality['matches'].append(f"Soul {soul} = Time {time_vib} (perfect internal alignment)")
            alignment_quality['score'] += 2
        elif abs(soul - time_vib) <= 2:
            alignment_quality['matches'].append(f"Soul {soul} ≈ Time {time_vib} (good internal alignment)")
            alignment_quality['score'] += 1
        else:
            alignment_quality['conflicts'].append(f"Soul {soul} ≠ Time {time_vib} (internal conflict)")
            alignment_quality['score'] -= 1
        if outer == day_vib:
            alignment_quality['matches'].append(f"Outer {outer} = Day {day_vib} (perfect external alignment)")
            alignment_quality['score'] += 2
        elif abs(outer - day_vib) <= 2:
            alignment_quality['matches'].append(f"Outer {outer} ≈ Day {day_vib} (good external alignment)")
            alignment_quality['score'] += 1
        else:
            alignment_quality['conflicts'].append(f"Outer {outer} ≠ Day {day_vib} (external conflict)")
            alignment_quality['score'] -= 1
        if day_vib == 3:
            if outer in [1, 3, 5]:
                alignment_quality['matches'].append(f"Outer {outer} matches creative day energy")
                alignment_quality['score'] += 1
            elif outer in [4, 7]:
                alignment_quality['conflicts'].append(f"Outer {outer} too slow/defensive for creative day")
                alignment_quality['score'] -= 1
        if time_vib == 5:
            if outer in [5, 1, 3]:
                alignment_quality['matches'].append(f"Outer {outer} matches fast time energy")
                alignment_quality['score'] += 1
            elif outer in [4, 7, 2]:
                alignment_quality['conflicts'].append(f"Outer {outer} too slow/organized for surprising time")
                alignment_quality['score'] -= 1
        return alignment_quality

    def calculate_composite_traits(self, core, soul, outer):
        def reduce_number(n):
            if n in [11, 22, 33]:
                return n
            while n > 9:
                n = sum(int(d) for d in str(n))
            return n
        core = reduce_number(core)
        soul = reduce_number(soul)
        outer = reduce_number(outer)
        core_traits = self.trait_map.get(core, self.trait_map[1])
        soul_traits = self.trait_map.get(soul, self.trait_map[1])
        outer_traits = self.trait_map.get(outer, self.trait_map[1])
        composite = {}
        for trait in ['A', 'D', 'C', 'S', 'T', 'P']:
            composite[trait] = (
                0.5 * outer_traits[trait] +
                0.3 * soul_traits[trait] +
                0.2 * core_traits[trait]
            )
        return composite

    def calculate_alignment(self, team_offense, day_vib, time_vib):
        day_tendency = self.day_tendencies.get(day_vib, 0.50)
        time_tendency = self.day_tendencies.get(time_vib, 0.50)
        day_align = 1 - abs(team_offense - day_tendency)
        time_align = 1 - abs(team_offense - time_tendency)
        return day_align, time_align

    def calculate_match_score(self, composite, day_align, time_align, physical):
        offense = composite['A']
        defense = composite['D']
        score = (
            0.45 * offense +
            0.20 * ((day_align + time_align) / 2) +
            0.20 * (1 - defense) +
            0.15 * physical
        )
        return score

    def analyze_match(self, team1_nums, team2_nums, date_str, time_str):
        day, month, year = map(int, date_str.split('-'))
        hour, minute = map(int, time_str.split(':'))
        date_sum = day + month + year
        day_vib = sum(int(d) for d in str(date_sum))
        while day_vib > 9:
            day_vib = sum(int(d) for d in str(day_vib))
        time_sum = hour + minute
        time_vib = sum(int(d) for d in str(time_sum))
        while time_vib > 9 and time_vib not in [11, 22]:
            time_vib = sum(int(d) for d in str(time_vib))
        team1_composite = self.calculate_composite_traits(*team1_nums)
        team1_day_align, team1_time_align = self.calculate_alignment(
            team1_composite['A'], day_vib, time_vib
        )
        team1_score = self.calculate_match_score(
            team1_composite, team1_day_align, team1_time_align, team1_composite['P']
        )
        team2_composite = self.calculate_composite_traits(*team2_nums)
        team2_day_align, team2_time_align = self.calculate_alignment(
            team2_composite['A'], day_vib, time_vib
        )
        team2_score = self.calculate_match_score(
            team2_composite, team2_day_align, team2_time_align, team2_composite['P']
        )
        team1_cosmic_align = self.analyze_alignment_with_cosmic(team1_nums, day_vib, time_vib)
        team2_cosmic_align = self.analyze_alignment_with_cosmic(team2_nums, day_vib, time_vib)
        score_diff = abs(team1_score - team2_score)
        if score_diff < 0.05:
            winner = 'Draw'
        elif team1_score > team2_score:
            winner = 'Team 1'
        else:
            winner = 'Team 2'
        return {
            'day_vibration': day_vib,
            'time_vibration': time_vib,
            'date_calculation': f"{day}+{month}+{year}={date_sum} → {day_vib}",
            'time_calculation': f"{hour}+{minute}={time_sum} → {time_vib}",
            'team1': {
                'composite': team1_composite,
                'day_align': team1_day_align,
                'time_align': team1_time_align,
                'score': team1_score,
                'original_nums': team1_nums,
                'cosmic_alignment': team1_cosmic_align
            },
            'team2': {
                'composite': team2_composite,
                'day_align': team2_day_align,
                'time_align': team2_time_align,
                'score': team2_score,
                'original_nums': team2_nums,
                'cosmic_alignment': team2_cosmic_align
            },
            'winner': winner,
            'confidence': min(95, max(60, int((score_diff * 100) + 70)))
        }

# ============= MYSTIC FOOTBALL ORACLE CLASS =============
class MysticFootballOracle:
    def __init__(self):
        self.sacred_numbers = {
            1: {"power": "Leadership", "energy": "Dominance", "element": "Fire"},
            2: {"power": "Balance", "energy": "Harmony", "element": "Water"},
            3: {"power": "Creation", "energy": "Growth", "element": "Air"},
            4: {"power": "Stability", "energy": "Foundation", "element": "Earth"},
            5: {"power": "Change", "energy": "Adventure", "element": "Spirit"},
            6: {"power": "Love", "energy": "Nurturing", "element": "Venus"},
            7: {"power": "Wisdom", "energy": "Mysticism", "element": "Neptune"},
            8: {"power": "Success", "energy": "Material", "element": "Saturn"},
            9: {"power": "Completion", "energy": "Universal", "element": "Mars"},
            11: {"power": "Intuition", "energy": "Enlightenment", "element": "Master"},
            22: {"power": "Master Builder", "energy": "Manifestation", "element": "Master"}
        }
        self.vibrational_predictions = {
            1: "Dominant Victory - Leadership Energy Prevails",
            2: "Balanced Draw - Harmony in Competition", 
            3: "Creative Goals - Multiple Scorers",
            4: "Defensive Stability - Under 2.5 Goals",
            5: "Chaotic Change - Over 3.5 Goals",
            6: "Loving Game - Both Teams Score",
            7: "Mystical Events - Unexpected Outcome",
            8: "Material Success - Profitable Match",
            9: "Complete Performance - Total Domination",
            10: "New Cycle - Fresh Energy",
            11: "Intuitive Victory - Underdog Wins",
            12: "Time Completion - 90th Minute Goal",
            13: "Transformation - Game Changer",
            14: "Freedom Expression - Open Play",
            15: "Magnetic Draw - Crowd Pleaser",
            16: "Tower Moment - Dramatic Turn",
            17: "Star Alignment - Perfect Performance",
            18: "Moon Illusion - Deceptive Scoreline",
            19: "Sun Victory - Clear Winner",
            20: "Judgment Day - VAR Decision",
            21: "World Harmony - Beautiful Game",
            22: "Master Performance - Legendary Match"
        }
        self.letter_vibrations = {
            'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5, 'F': 6, 'G': 7, 'H': 8, 'I': 9,
            'J': 1, 'K': 2, 'L': 3, 'M': 4, 'N': 5, 'O': 6, 'P': 7, 'Q': 8, 'R': 9,
            'S': 1, 'T': 2, 'U': 3, 'V': 4, 'W': 5, 'X': 6, 'Y': 7, 'Z': 8
        }

    def calculate_name_vibration(self, name):
        name = name.upper().replace(" ", "")
        primary = sum(self.letter_vibrations.get(char, 0) for char in name)
        while primary > 22 and primary not in [11, 22, 33]:
            primary = sum(int(digit) for digit in str(primary))
        return primary

    def calculate_vowel_power(self, name):
        vowels = "AEIOU"
        vowel_sum = sum(self.letter_vibrations[char] for char in name.upper() if char in vowels)
        while vowel_sum > 9 and vowel_sum not in [11, 22]:
            vowel_sum = sum(int(digit) for digit in str(vowel_sum))
        return vowel_sum

    def calculate_consonant_power(self, name):
        vowels = "AEIOU"
        consonant_sum = sum(self.letter_vibrations[char] for char in name.upper() 
                           if char.isalpha() and char not in vowels)
        while consonant_sum > 9 and consonant_sum not in [11, 22]:
            consonant_sum = sum(int(digit) for digit in str(consonant_sum))
        return consonant_sum

    def get_cosmic_timing(self, use_current_date=True):
        if use_current_date:
            now = datetime.now()
        else:
            now = datetime(2024, 1, 1)
        day_vibration = now.day
        while day_vibration > 9:
            day_vibration = sum(int(d) for d in str(day_vibration))
        month_vibration = now.month
        while month_vibration > 9:
            month_vibration = sum(int(d) for d in str(month_vibration))
        year_vibration = now.year
        while year_vibration > 9:
            year_vibration = sum(int(d) for d in str(year_vibration))
        universal_day = day_vibration + month_vibration + year_vibration
        while universal_day > 9 and universal_day not in [11, 22]:
            universal_day = sum(int(d) for d in str(universal_day))
        return {
            'day': day_vibration,
            'month': month_vibration, 
            'year': year_vibration,
            'universal': universal_day
        }

    def calculate_golden_ratio_influence(self, team1_vib, team2_vib):
        phi = 1.618033988749
        ratio = max(team1_vib, team2_vib) / max(min(team1_vib, team2_vib), 1)
        if abs(ratio - phi) < 0.1:
            return "GOLDEN HARMONY", 1.0
        elif ratio > phi:
            return "IMBALANCED POWER", 0.7
        else:
            return "STABLE FOUNDATION", 0.8

    def analyze_name_compatibility(self, team1, team2):
        team1_vib = self.calculate_name_vibration(team1)
        team2_vib = self.calculate_name_vibration(team2)
        team1_soul = self.calculate_vowel_power(team1)
        team2_soul = self.calculate_vowel_power(team2)
        team1_outer = self.calculate_consonant_power(team1)
        team2_outer = self.calculate_consonant_power(team2)
        return {
            'team1': {'core': team1_vib, 'soul': team1_soul, 'outer': team1_outer},
            'team2': {'core': team2_vib, 'soul': team2_soul, 'outer': team2_outer}
        }

    def divine_prediction_algorithm(self, team1, team2, round_num=1, cosmic_seed=None, use_current_date=False):
        compatibility = self.analyze_name_compatibility(team1, team2)
        team1_power = compatibility['team1']
        team2_power = compatibility['team2']
        cosmic = self.get_cosmic_timing(use_current_date)
        harmony_type, harmony_strength = self.calculate_golden_ratio_influence(
            team1_power['core'], team2_power['core']
        )
        primary_force = (team1_power['core'] + team2_power['core'] + cosmic['universal']) % 22 + 1
        soul_battle = abs(team1_power['soul'] - team2_power['soul'])
        outer_clash = abs(team1_power['outer'] - team2_power['outer'])
        round_energy = round_num % 9 + 1
        stable_time = abs(hash(f"{team1}{team2}{round_num}")) % 1000
        if cosmic_seed:
            seed_vib = self.calculate_name_vibration(str(cosmic_seed))
        else:
            seed_vib = 0
        final_vibration = (
            primary_force * 3 +
            soul_battle * 2 +
            outer_clash +
            round_energy +
            (stable_time % 22) +
            seed_vib
        ) % len(self.vibrational_predictions) + 1
        return {
            'prediction_id': final_vibration,
            'team1_analysis': team1_power,
            'team2_analysis': team2_power,
            'cosmic_forces': cosmic,
            'harmony': harmony_type,
            'primary_force': primary_force
        }

    def generate_mystical_insight(self, analysis, team1, team2):
        team1_core = analysis['team1_analysis']['core']
        team2_core = analysis['team2_analysis']['core']
        insights = []
        if team1_core in self.sacred_numbers:
            insights.append(f"{team1} carries {self.sacred_numbers[team1_core]['power']} energy")
        if team2_core in self.sacred_numbers:
            insights.append(f"{team2} embodies {self.sacred_numbers[team2_core]['energy']} vibration")
        universal = analysis['cosmic_forces']['universal']
        if universal in self.sacred_numbers:
            insights.append(f"Universal energy: {self.sacred_numbers[universal]['element']}")
        insights.append(f"Divine proportion shows: {analysis['harmony']}")
        return insights

# ============= STREAMLIT APP =============
def main():
    st.set_page_config(page_title="⚽ Football Predictor", layout="wide")
    if 'analysis_done' not in st.session_state:
        st.session_state.analysis_done = False
    if 'analysis' not in st.session_state:
        st.session_state.analysis = None
    if 'team1' not in st.session_state:
        st.session_state.team1 = "Arsenal"
    if 'team2' not in st.session_state:
        st.session_state.team2 = "Liverpool"
    if 'match_date' not in st.session_state:
        st.session_state.match_date = datetime.now().date()
    if 'match_time' not in st.session_state:
        st.session_state.match_time = datetime.now().time()

    st.title("⚽ Football Match Predictor")
    st.markdown("### Advanced Numerology Analysis")

    oracle = MysticFootballOracle()
    advanced_analyzer = AdvancedNumerologyAnalyzer()

    with st.sidebar:
        st.header("⚙️ Match Configuration")
        team1 = st.text_input("Team 1 Name:", value=st.session_state.team1)
        team2 = st.text_input("Team 2 Name:", value=st.session_state.team2)
        round_num = st.slider("Round Number:", min_value=1, max_value=38, value=1)
        cosmic_seed = st.text_input("Cosmic Seed (optional):")
        st.markdown("---")
        use_current_date = st.checkbox("Use Current Date for Cosmic Timing", value=False)
        predict_button = st.button("🔮 Generate Predictions", type="primary", use_container_width=True)
        st.info("💡 Stable predictions: same inputs = same outputs")

    if predict_button and team1 and team2:
        st.session_state.analysis_done = True
        st.session_state.team1 = team1
        st.session_state.team2 = team2
        st.session_state.round_num = round_num
        st.session_state.cosmic_seed = cosmic_seed
        st.session_state.use_current_date = use_current_date
        st.session_state.analysis = oracle.divine_prediction_algorithm(
            team1, team2, round_num, 
            cosmic_seed if cosmic_seed else None,
            use_current_date=use_current_date
        )

    if st.session_state.analysis_done and st.session_state.analysis:
        analysis = st.session_state.analysis
        team1 = st.session_state.team1
        team2 = st.session_state.team2
        round_num = st.session_state.round_num
        cosmic_seed = st.session_state.cosmic_seed
        use_current_date = st.session_state.use_current_date

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("## 🔮 Mystical Oracle")
            st.markdown("*Ancient Numerology*")
            prediction = oracle.vibrational_predictions[analysis['prediction_id']]
            st.info(f"**Match:** {team1.upper()} vs {team2.upper()}")
            with st.expander("📜 Numerological Analysis", expanded=True):
                col1a, col1b = st.columns(2)
                with col1a:
                    st.markdown(f"**{team1.upper()}:**")
                    st.write(f"Core: {analysis['team1_analysis']['core']}")
                    st.write(f"Soul: {analysis['team1_analysis']['soul']}")
                    st.write(f"Outer: {analysis['team1_analysis']['outer']}")
                with col1b:
                    st.markdown(f"**{team2.upper()}:**")
                    st.write(f"Core: {analysis['team2_analysis']['core']}")
                    st.write(f"Soul: {analysis['team2_analysis']['soul']}")
                    st.write(f"Outer: {analysis['team2_analysis']['outer']}")
            with st.expander("🌌 Cosmic Influences"):
                cosmic = analysis['cosmic_forces']
                col1c, col1d = st.columns(2)
                with col1c:
                    st.metric("Day Energy", cosmic['day'])
                    st.metric("Month Power", cosmic['month'])
                with col1d:
                    st.metric("Year Vibration", cosmic['year'])
                    st.metric("Universal Day", cosmic['universal'])
                st.write(f"**Divine Harmony:** {analysis['harmony']}")
            st.success(f"**⚡ PREDICTION:**\n{prediction}")
            harmony_bonus = 20 if "GOLDEN" in analysis['harmony'] else 10
            base_confidence = abs(hash(f"{team1}{team2}{round_num}{cosmic_seed}")) % 15 + 70
            confidence = min(95, base_confidence + harmony_bonus)
            st.metric("Confidence", f"{confidence}%")

        st.markdown("---")
        st.markdown("## 🔬 Advanced Numerology Analysis")
        st.markdown("*ChatGPT-Style Deep Analysis*")
        adv_col1, adv_col2, adv_col3 = st.columns(3)
        with adv_col1:
            new_date = st.date_input("Match Date:", value=st.session_state.match_date, key="date_input")
            if new_date != st.session_state.match_date:
                st.session_state.match_date = new_date
            date_str = st.session_state.match_date.strftime("%d-%m-%Y")
        with adv_col2:
            new_time = st.time_input("Match Time:", value=st.session_state.match_time, key="time_input")
            if new_time != st.session_state.match_time:
                st.session_state.match_time = new_time
            time_str = st.session_state.match_time.strftime("%H:%M")
        with adv_col3:
            st.write("")
            st.write("")
            run_advanced = st.button("🔬 Run Advanced Analysis", use_container_width=True)

        if run_advanced:
            team1_nums = (
                analysis['team1_analysis']['core'],
                analysis['team1_analysis']['soul'],
                analysis['team1_analysis']['outer']
            )
            team2_nums = (
                analysis['team2_analysis']['core'],
                analysis['team2_analysis']['soul'],
                analysis['team2_analysis']['outer']
            )
            result = advanced_analyzer.analyze_match(team1_nums, team2_nums, date_str, time_str)

            # Generate Energy Table
            energy_table_md = generate_energy_markdown_table(
                team1, team1_nums[0], team1_nums[1], team1_nums[2], result['team1']['composite']['C'], result['team1']['score'],
                team2, team2_nums[0], team2_nums[1], team2_nums[2], result['team2']['composite']['C'], result['team2']['score'],
                result['day_vibration'], result['time_vibration']
            )

            st.markdown("---")
            st.markdown("### 🧭 Energy Compatibility Table")
            st.markdown(energy_table_md)

            st.markdown("---")
            st.markdown("### 📊 Calculated Traits")
            team_col1, team_col2 = st.columns(2)
            with team_col1:
                st.markdown(f"## 🔴 {team1.upper()}")
                st.write(f"⚔️ Offense: {result['team1']['composite']['A']:.3f}")
                st.write(f"🛡️ Defense: {result['team1']['composite']['D']:.3f}")
                st.write(f"🎨 Creativity: {result['team1']['composite']['C']:.3f}")
                st.write(f"⚡ Speed: {result['team1']['composite']['S']:.3f}")
                st.write(f"📅 Day Alignment: {result['team1']['day_align']:.3f}")
                st.write(f"⏰ Time Alignment: {result['team1']['time_align']:.3f}")
                st.metric("**Final Score**", f"{result['team1']['score']:.4f}")
            with team_col2:
                st.markdown(f"## 🟢 {team2.upper()}")
                st.write(f"⚔️ Offense: {result['team2']['composite']['A']:.3f}")
                st.write(f"🛡️ Defense: {result['team2']['composite']['D']:.3f}")
                st.write(f"🎨 Creativity: {result['team2']['composite']['C']:.3f}")
                st.write(f"⚡ Speed: {result['team2']['composite']['S']:.3f}")
                st.write(f"📅 Day Alignment: {result['team2']['day_align']:.3f}")
                st.write(f"⏰ Time Alignment: {result['team2']['time_align']:.3f}")
                st.metric("**Final Score**", f"{result['team2']['score']:.4f}")

            st.markdown("---")
            st.markdown("### ⚖️ Comparative Energy Analysis")
            team1_cosmic_score = result['team1']['cosmic_alignment']['score']
            team2_cosmic_score = result['team2']['cosmic_alignment']['score']
            comp_col1, comp_col2 = st.columns(2)
            with comp_col1:
                st.markdown(f"**🔴 {team1.upper()}:**")
                st.write(f"Cosmic Alignment Score: {team1_cosmic_score}")
                if result['team1']['cosmic_alignment']['matches']:
                    st.success("✅ Alignments:")
                    for match in result['team1']['cosmic_alignment']['matches']:
                        st.write(f"• {match}")
                if result['team1']['cosmic_alignment']['conflicts']:
                    st.warning("⚠️ Conflicts:")
                    for conflict in result['team1']['cosmic_alignment']['conflicts']:
                        st.write(f"• {conflict}")
            with comp_col2:
                st.markdown(f"**🟢 {team2.upper()}:**")
                st.write(f"Cosmic Alignment Score: {team2_cosmic_score}")
                if result['team2']['cosmic_alignment']['matches']:
                    st.success("✅ Alignments:")
                    for match in result['team2']['cosmic_alignment']['matches']:
                        st.write(f"• {match}")
                if result['team2']['cosmic_alignment']['conflicts']:
                    st.warning("⚠️ Conflicts:")
                    for conflict in result['team2']['cosmic_alignment']['conflicts']:
                        st.write(f"• {conflict}")

            st.markdown("---")
            st.markdown("### 🔑 Key Insight")
            if team1_cosmic_score > team2_cosmic_score:
                st.success(f"""
                🇦🇪 **{team1}** أكثر انسجاماً مع طاقة اليوم/الساعة. الطاقة الداخلية تُترجم بشكل أفضل للملعب.
                🇬🇧 **{team1}** better aligned with day/time energy. Internal energy translates better to the field.
                """)
            elif team2_cosmic_score > team1_cosmic_score:
                st.success(f"""
                🇦🇪 **{team2}** أكثر انسجاماً مع طاقة اليوم/الساعة. الطاقة الداخلية تُترجم بشكل أفضل للملعب.
                🇬🇧 **{team2}** better aligned with day/time energy. Internal energy translates better to the field.
                """)
            else:
                st.info("""
                🇦🇪 الفريقان متقاربان في الانسجام الكوني.
                🇬🇧 Both teams similarly aligned cosmically.
                """)

    elif not team1 or not team2:
        st.warning("⚠️ Please enter both team names")
    else:
        st.markdown("""
        ## Welcome to Football Predictor
        This app uses **ChatGPT-style numerology analysis** to predict match outcomes.
        ### Features:
        - 🔮 Mystical Oracle (traditional numerology)
        - 🔬 Advanced Analysis (deep cosmic alignment)
        Enter team names and click "Generate Predictions" to start!
        """)

if __name__ == "__main__":
    main()