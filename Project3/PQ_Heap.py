import dis
import math
from os import error
from CS4412Graph import CS4412Graph, CS4412GraphNode
from PQ import PQ
from math import floor

class PQ_Heap(PQ):

	def __init__(self, network:CS4412Graph, dist_arr:list):
		self.ptr_arr = [-2] * len(network.nodes)	# array of indexes in heap. ptr_arr[x] -> x's index in heap
		self.heap = [-2] * len(network.nodes)		# binary heap (minimum-on-top)
		self.next_i = 0
		self.make_queue(network, dist_arr)
		return
	
	def make_queue(self, network:CS4412Graph, dist_arr:list):
		'''Adds all nodes to heap-queue.'''
		assert(type(network.nodes[0]) == CS4412GraphNode)

		for node in network.nodes:
			self.insert(node, dist_arr)

		return
	
	def insert(self, node:CS4412GraphNode, dist_arr:list[float]):	#is this extra parameter going to be an issue?
		'''Adds new node to heap-queue, in it's appropriate place. O(logV)'''
		assert(type(node) == CS4412GraphNode)

		c = self.append(node)

		if(c == 0): return

		#BUBBLE-UP
		self.bubble_up(c, dist_arr)

	
	def pop_min(self, dist_arr:list[float]) -> CS4412GraphNode:	
		'''Given a reference to the distances,
		Pops minimum-distance node from heap-queue. 
		NOTE that dist and value mean the same thing here. O(logV)'''
		assert(not self.is_empty())

		p = 0	#p is parent index
		end = self.next_i-1
		min = self.put(end, p)

		#BUBBLE-DOWN:
		self.bubble_down( p, dist_arr )

		return min
	
	def decrease_key(self, node:CS4412GraphNode, dist_arr:list, new_dist:float, prev_arr:list, new_prev:int):
		'''Decreases the key of node. O(logV)'''
		if self.is_empty(): return

		#update dist and prev arrays 
		dist_arr[node.node_id] = new_dist
		prev_arr[node.node_id] = new_prev

		#BUBBLE-UP
		c = self.ptr_arr[node.node_id]
		if c < 0 or self.heap[c] == None: 
			self.append(node)
			c = self.ptr_arr[node.node_id]
		self.bubble_up(c, dist_arr)

		return 
	
	def is_empty(self) -> bool:	#complete
		return self.next_i <= 0
	
	#HEAP-ONLY
	def parent_i(self, child_index:int) -> int:
		assert(child_index >= 0)
		return math.floor(child_index+1/2)-1		
	
	#HEAP-ONLY
	def left_i(self, parent_index:int) -> int:
		return 2*parent_index + 1					
	
	#HEAP-ONLY
	def right_i(self, parent_index:int) -> int:
		return 2*parent_index + 2					
	
	#HEAP-ONLY
	def swap(self, i_1:int, i_2:int) -> CS4412GraphNode:
		'''swaps two nodes' spots in the heap and pointer array'''
		assert(not self.is_empty())
		assert( self.heap[i_1] != None and self.heap[i_2] != None )	#ensure heap has elements at both indexes

		#swap pointers in ptr_arr
		temp = self.ptr_arr[i_1] 
		self.ptr_arr[i_1] = self.ptr_arr[i_2]
		self.ptr_arr[i_2] = temp

		#swap values in heap
		node_1 = self.heap[i_1]
		self.heap[i_1] = self.heap[i_2]
		self.heap[i_2] = node_1

		return node_1	#allows swap to also pop first value
	
	def put(self, i_src:int, i_dest:int) -> CS4412GraphNode:
		'''moves node at heap[i_src] to heap[i_dest] and adjust pointer array. '''
		assert( self.heap[i_src] != None)	#ensure heap has elements at src

		#move pointers in ptr_arr
		self.ptr_arr[i_dest] = self.ptr_arr[i_src]
		self.ptr_arr[i_src] = -1		
		self.next_i -=1		#bad. operates on assumption we are removing the last element. need to change function.

		#move values in heap
		node_dest = self.heap[i_dest]
		self.heap[i_dest] = self.heap[i_src]
		self.heap[i_src] = None

		return node_dest

	def append(self, node:CS4412GraphNode) -> int:
		'''adds node to end of heap (bottom right node).'''
		self.heap[self.next_i] = node
		self.ptr_arr[node.node_id] = self.next_i
		self.next_i +=1
		
		return self.next_i -1	#returns the index of the node we just appended




	#HEAP-ONLY
	def bubble_up(self, c:int, dist_arr:list):
		'''Bubbles-up a node in the heap at index c.'''
		assert(c >= 0)
		while(True):		#breaks with break statement
			if c == 0: break	#if c is already the parent, quit
			p = self.parent_i(c)
			#compare child dist to parent distance
			c_dist = dist_arr[self.heap[c].node_id]
			p_dist = dist_arr[self.heap[p].node_id]
			if c_dist < p_dist:
				#swap child and parent
				self.swap(c, p)
				#set c to p
				c = p
			else: break

		return
	
	#HEAP-ONLY
	def bubble_down(self, p:int, dist_arr:list):
		'''Bubbles-down a node in the heap at index p.'''
		while(True):	#breaks with break statement
			#find the lowest-dist node between the parent and the children
			#find child indexes:
			l = self.left_i(p)	
			r = self.right_i(p)
			if r > self.next_i-1: break	#if we are out-of-bounds, stop. assumes heap length -1 = last node
			#find parent + child distances
			i_dist = dist_arr[self.heap[p].node_id]
			l_dist = dist_arr[self.heap[l].node_id]
			r_dist = dist_arr[self.heap[r].node_id]
			#find minimum distance
			min_dist = min( i_dist, l_dist, r_dist )
			
			if min_dist == i_dist:
				break
			elif min_dist == l_dist:
				#swap p and l
				self.swap(p, l)
				#move p to l
				p = l
			elif min_dist == r_dist:
				#swap p and r
				self.swap(p, r)
				#move p to r
				p = r
