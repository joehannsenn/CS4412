from os import error
from PQ import PQ
from CS4412Graph import CS4412Graph, CS4412GraphNode

class PQ_Array(PQ):

	def __init__(self, network:CS4412Graph, dist_arr:list):
		self.arr = [] 
		self.make_queue(network)
		return
	
	def make_queue(self, network:CS4412Graph):
		'''Adds all nodes to array-queue.'''
		assert(type(network.nodes[0]) == CS4412GraphNode)

		for csgraphnode in network.nodes:
			self.arr.append(csgraphnode)
	
	def insert(self, node:CS4412GraphNode):
		'''Appends new node to end of array-queue. O(1)'''
		assert(type(node) == CS4412GraphNode)
		self.arr.append(node)
	
	def pop_min(self, dist_arr:list[float]) -> CS4412GraphNode:
		'''Given a reference to the distances,
		Pops minimum-value node from array-queue. O(V)'''
		assert(not self.is_empty())

		min_arr_i = 0
		min_dist = dist_arr[min_arr_i] 
		for arr_i in range(len(self.arr)):
			temp_dist = dist_arr[self.arr[arr_i].node_id]
			if temp_dist < min_dist:
				min_arr_i = arr_i
				min_dist = temp_dist 

		return self.arr.pop(min_arr_i)
	

	def decrease_key(self, node:CS4412GraphNode, dist_arr:list, new_dist:float, 
				  prev_arr:list, new_prev:int):
		'''Decreases the dist of node. O(1)'''
		#update distance and previous arrays
		dist_arr[node.node_id] = new_dist
		prev_arr[node.node_id] = new_prev

		""" 
		index = self.find_index_by_id(node.node_id, self.arr)
		#re-insert to adjust for new key
		if index == -1: self.insert( node )
		#pop and re-insert to adjust for new key
		else: self.insert( self.arr.pop(index) )
		
	#ARRAY-ONLY
	def find_index_by_id(self, node_id:int, arr:list[CS4412GraphNode]) -> int:
		'''Returns the index of a given node by searching for it's ID.
		Returns -1 if not found.'''
		if self.is_empty(): return -1
		#scan queue array for node with same node_id
		for i in range(len(self.arr)):
			if arr[i].node_id == node_id:
				return i
		return -1 """ 
		#I just had a realization that this ^ function and a half is completely unnessary. 
		#because the array doesn't need to be ordered by key.

		#I'm leaving in this comment as a monument to my sins
	

	def is_empty(self) -> bool: #complete, verified
		return len(self.arr) == 0