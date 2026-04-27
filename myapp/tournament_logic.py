import math
import random
from django.db import transaction
from .models import Match, Team

def generate_bracket(sport):
    """
    Generates a single-elimination tournament bracket for a given sport.
    """
    teams = list(sport.teams.filter(status='approved'))
    num_teams = len(teams)
    
    if num_teams < 2:
        return False, "At least 2 approved teams are required."
    
    random.shuffle(teams)
    
    # Calculate number of rounds
    num_rounds = math.ceil(math.log2(num_teams))
    total_matches_needed = 2**num_rounds - 1 # Full tree
    
    with transaction.atomic():
        # Clear existing matches for this sport
        sport.matches.all().delete()
        
        # 1. Create all match placeholders for all rounds
        # We build from the final (Round R) back to Round 1
        all_matches = {} # (round, match_num) -> Match object
        
        for r in range(num_rounds, 0, -1):
            num_matches_in_round = 2**(num_rounds - r)
            for m in range(1, num_matches_in_round + 1):
                match = Match.objects.create(
                    sport=sport,
                    round_number=r,
                    match_number=m
                )
                all_matches[(r, m)] = match
                
                # Link to next match
                if r < num_rounds:
                    next_r = r + 1
                    next_m = (m + 1) // 2
                    match.next_match = all_matches[(next_r, next_m)]
                    match.save()
        
        # 2. Fill Round 1 with teams
        # Round 1 is r=1. Number of matches is 2^(num_rounds - 1)
        round1_matches = [all_matches[(1, m)] for m in range(1, 2**(num_rounds - 1) + 1)]
        
        p2 = 2**(num_rounds - 1)
        teams_in_r1 = (num_teams - p2) * 2
        
        # Teams to play in Round 1
        r1_team_pool = teams[:teams_in_r1]
        # Teams directly to Round 2
        r2_team_pool = teams[teams_in_r1:]
        
        # Assign to Round 1 matches
        for i in range(0, len(r1_team_pool), 2):
            match = round1_matches[i // 2]
            match.team1 = r1_team_pool[i]
            match.team2 = r1_team_pool[i+1]
            match.save()
            
        r2_matches = [all_matches[(2, m)] for m in range(1, 2**(num_rounds - 2) + 1)] if num_rounds > 1 else []
        
        # Slot index in Round 2
        r2_slot_idx = (teams_in_r1 // 2) 
        
        # Assign r2_team_pool to Round 2 matches
        for i, team in enumerate(r2_team_pool):
            slot_pos = r2_slot_idx + i
            match_idx = slot_pos // 2
            match = r2_matches[match_idx]
            if slot_pos % 2 == 0:
                match.team1 = team
            else:
                match.team2 = team
            match.save()
            
        sport.is_tournament_started = True
        sport.save()
        
    return True, "Tournament bracket generated successfully."

def update_match_winner(match, winner):
    """
    Updates the winner of a match and progresses them to the next match.
    """
    if winner not in [match.team1, match.team2]:
        return False, "Winner must be one of the competing teams."
    
    with transaction.atomic():
        match.winner = winner
        match.is_completed = True
        match.save()
        
        if match.next_match:
            # Check if this match was team1 or team2 for the next match
            if match.match_number % 2 != 0:
                match.next_match.team1 = winner
            else:
                match.next_match.team2 = winner
            match.next_match.save()
        else:
            # This was the final
            sport = match.sport
            sport.tournament_winner = winner
            sport.save()
            
    return True, "Winner updated and progressed successfully."
