#!/usr/bin/python3

import string

from networkx import reconstruct_path
from which_pyqt import PYQT_VER
if PYQT_VER == 'PYQT5':
	from PyQt5.QtCore import QLineF, QPointF
elif PYQT_VER == 'PYQT4':
	from PyQt4.QtCore import QLineF, QPointF
else:
	raise Exception('Unsupported Version of PyQt: {}'.format(PYQT_VER))

import math
import time

#ADDED BY JOEHANNSENN
import numpy as np
import TableEntry as te
from collections import deque

# Used to compute the bandwidth for banded version
MAXINDELS = 3

# Used to implement Needleman-Wunsch scoring
MATCH = -3
INDEL = 5
SUB = 1

class GeneSequencing:

	def __init__( self ):
		pass
# This is the method called by the GUI.  _sequences_ is a list of the ten sequences, _table_ is a
# handle to the GUI so it can be updated as you find results, _banded_ is a boolean that tells
# you whether you should compute a banded alignment or full alignment, and _align_length_ tells you 
# how many base pairs to use in computing the alignment

	def align( self, sequences, table, banded, align_length):
		self.banded = banded
		self.MaxCharactersToAlign = align_length
		results = []

		for i in range(len(sequences)):
			jresults = []
			for j in range(len(sequences)):

				if(j < i):
					s = {}
				else:
###################################################################################################
# my code populates the three variables: score, alignment1 and alignment2
					if banded: 
						temp = self.banded_alignment(sequences[i], sequences[j], align_length)
					else:
						temp = self.unbanded_alignment(sequences[i], sequences[j], align_length)

					score = temp[0]
					alignment1 = temp[1]
					alignment2 = temp[2]
###################################################################################################					
					s = {'align_cost':score, 'seqi_first100':alignment1, 'seqj_first100':alignment2}
					#print(f"i = {i}, j = {j}.")	#debug
					if i == 2 and j == 9: print(f"seq 3: {"".join(alignment1[:100])}\nseq 10: {"".join(alignment2[:100])}")	#debug
					table.item(i,j).setText('{}'.format(int(score) if score != math.inf else score))
					table.update()	
				jresults.append(s)
			results.append(jresults)
		return results

	#UNBANDED ALGORITHMS
	def unbanded_alignment( self, sequence_t:str, sequence_l:str, align_length:int ) -> tuple:
		'''IN: Two string sequences. How many characters in sequence to align.
		OUT: A tuple of the form (optimal_cost, alignment1, alignment2)
		COMPLEXITY: n*m time & space.'''

		#find size of table (m rows  x  n columns)
		n = 1+min(len(sequence_t), align_length)
		m = 1+min(len(sequence_l), align_length)

		#create alignment table of CostPrevs.
		AT = np.full( (1+m,1+n), te.CostPrev(0, None, 0, 0) )

		#Fill left/top edges with initial values.
		AT[0,0] = te.CostPrev(0, None, 0, 0)
		for a in range(1,  n ): 
			AT[0,a] = te.CostPrev(a*INDEL, AT[0,a-1], 0, a)
		for b in range(1,  m ): 
			AT[b,0] = te.CostPrev(b*INDEL, AT[b-1,0], b, 0)

		#FILL TABLE
		for i in range(1, m):
			for j in range(1, n):
				is_match = sequence_l[i-1] == sequence_t[j-1]
				self.unbanded_set_entry(i, j, AT, is_match)

		#EXTRACT FINAL COST
		score = AT[m-1, n-1].cost
				
		#RECONSTRUCT ALIGNMENTS
		AB = self.unbanded_reconstruct_alignment(AT, sequence_t, sequence_l, m, n)

		return (score, AB[0], AB[1])
	
	def unbanded_set_entry(self, i:int, j:int, AT, match:bool):
		'''IN: position of table element.
		OUT: Sets that position to a CostPrev with appropriate cost and backpointer.
		COMPLEXITY: Constant time & space.
		Does not return (void).'''

		#find position of neighbors (on which this entry depends)
		up =   AT[i-1,   j]
		left = AT[i,   j-1]
		diag_left = AT[i-1, j-1] 

		#find costs of neighbors
		up_cost =   up.cost   + INDEL
		left_cost = left.cost + INDEL
		diag_cost = diag_left.cost + MATCH*match + SUB*(not match)

		#find minimum cost using Needleman-Wunch algorithm
		costs = [left_cost, up_cost, diag_cost] 
		min_cost =  min(costs) 
		min_i = costs.index(min_cost)

		#match the minimum cost to the neighbor
		match min_i:
			case 0: prev = left
			case 1: prev = up
			case 2: prev = diag_left

		#fill entry with cost, previous node, and position
		AT[i,j] = te.CostPrev(min_cost, prev, i, j)

	def unbanded_reconstruct_alignment(self, AT, sequence_t:str, sequence_l:str, m:int, n:int) -> tuple:
		'''IN: Alignment Table, Two sequences.
		OUT: Two alignment strings.
		COMPLEXITY: Worst case: n+m time & space. Best Case: sqrt(n^2+m^2) time & space.'''

		current_node = AT[m-1, n-1]	#starts at bottom right of table

		#copy sequences into lists to allow inserting hyphens.
		alignment_t = list(sequence_t)
		alignment_l = list(sequence_l)

		#trace least-cost-path back to top left of table, while editing the spacing of the lists.
		while current_node.prev != None:
			#TODO: ADD EXCEPTION-HANDLING FOR OUT-OF-BOUNDS INDEXES? DIDN'T RUN INTO ISSUES BUT COULD BE A PROBLEM.
			#record positions for readability
			prev_i = current_node.prev.i
			prev_j = current_node.prev.j
			curr_i = current_node.i
			curr_j = current_node.j

			if   prev_i == curr_i   and prev_j == curr_j-1:	#LEFT/insert case 
				alignment_l.insert( current_node.i, '-')	#add gap in left string

			elif prev_i == curr_i-1 and prev_j == curr_j:	#UP/delete case 
				alignment_t.insert( current_node.j, '-')	#add gap in top string

			#NOTE that DIAGONAL_LEFT/sub/match case does not result in any sequence alterations.
			
			#continue to previous node
			current_node = current_node.prev

		#convert lists to string and return them.
		return ("".join(alignment_t), "".join(alignment_l))
	
	#BANDED ALGORITHMS
	#NOTE THAT I DID NOT SUCCEED IN IMPLEMENTING THE BANDED VERSION, SO THE ALGORITHM IS WRITTEN BELOW IN PSEUDOCODE FOR ANALYSIS.
	#Code fragments should be ignored as they are not guaranteed to be correct.
	def banded_alignment( self, sequence_t:str, sequence_l:str, align_length:int ) -> tuple:
		'''IN: Two string sequences. How many characters in sequence to align. Band Width.
		OUT: A tuple of the form (optimal_cost, alignment1, alignment2)
		COMPLEXITY: k*n time & space. (WHEN COMPLETE)'''

		return (0, "INCOMPLETE ALGORITHM", "SEE SOURCE CODE FOR PSEUDOCODE ALGORITHM")

		#find size of table (k rows  x  n columns)
		n = 1+min(len(sequence_t), align_length)
		k = MAXINDELS*2 + 1		#Bandwidth = k = 2*d + 1

		#create alignment table of invalid CostPrevs.
		AT = np.full( (1+k,1+n), te.CostPrev(-999999999, None, -1, -1) )

		#Fill left/top edges with initial values.


		#FILL TABLE



		#EXTRACT FINAL COST
		score = AT[k-1, n-1].cost	#wrong. fix.
				
		#RECONSTRUCT ALIGNMENTS
		AB = self.banded_reconstruct_alignment(AT, sequence_t, sequence_l, k, n)

		return (score, AB[0], AB[1])
	
	def banded_set_entry(self, i:int, j:int, AT, match:bool):
		'''IN: position of table element.
		OUT: Sets that position to a CostPrev with appropriate cost and backpointer.
		COMPLEXITY: Constant time & space.
		Does not return (void).'''

		#find position of neighbors (on which this entry depends)
		up =   		 AT[i-1,   j]
		diag_right = AT[i-1, j+1]
		left = 		 AT[i,   j-1]
 
		#find costs of neighbors
		up_cost =   up.cost   + INDEL
		left_cost = left.cost + INDEL
		diag_cost = diag_right.cost + MATCH*match + SUB*(not match)

		#find minimum cost using Needleman-Wunch algorithm
		costs = [left_cost, up_cost, diag_cost] 
		min_cost =  min(costs) 
		min_i = costs.index(min_cost)

		#match the minimum cost to the neighbor
		match min_i:
			case 0: prev = left
			case 1: prev = up
			case 2: prev = diag_right

		#fill entry with cost, previous node, and position
		AT[i,j] = te.CostPrev(min_cost, prev, i, j)

	def banded_reconstruct_alignment(self, AT, sequence_t:str, sequence_l:str, k:int, n:int) -> tuple:
		'''IN: Alignment Table, Two sequences.
		OUT: Two alignment strings.
		COMPLEXITY: Worst case: k+n time & space. Best Case: sqrt(k^2+n^2) time & space.'''

		current_node = AT[k-1, n-1]	#starts at bottom right of table? fix.

		#copy sequences into lists to allow inserting hyphens.
		alignment_t = list(sequence_t)
		alignment_l = list(sequence_l)

		#trace least-cost-path back to top left of table, while editing the spacing of the lists.
		while current_node.prev != None:
			#TODO: ADD EXCEPTION-HANDLING FOR OUT-OF-BOUNDS INDEXES
			#record positions for readability
			prev_i = current_node.prev.i
			prev_j = current_node.prev.j
			curr_i = current_node.i
			curr_j = current_node.j

			if   prev_i == curr_i   and prev_j == curr_j-1:	#LEFT/insert case 
				alignment_l.insert( current_node.i, '-')	#add gap in left string

			elif prev_i == curr_i-1 and prev_j == curr_j:	#DIAGONAL_RIGHT/delete case 
				alignment_t.insert( current_node.j, '-')	#add gap in top string

			#NOTE that UP/sub/match case does not result in any sequence alterations.
			
			#continue to previous node
			current_node = current_node.prev

		#convert lists to string and return them.
		return ("".join(alignment_t), "".join(alignment_l))