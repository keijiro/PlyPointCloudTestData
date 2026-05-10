class Pcg32:
    MULTIPLIER = 6364136223846793005
    MASK_64 = 0xffffffffffffffff
    MASK_32 = 0xffffffff

    def __init__(self, seed=0, sequence=1):
        self.state = 0
        self.increment = ((sequence << 1) | 1) & self.MASK_64
        self.next_uint32()
        self.state = (self.state + seed) & self.MASK_64
        self.next_uint32()

    def next_uint32(self):
        old_state = self.state
        self.state = (old_state * self.MULTIPLIER + self.increment) & self.MASK_64
        xorshifted = (((old_state >> 18) ^ old_state) >> 27) & self.MASK_32
        rotation = old_state >> 59
        return ((xorshifted >> rotation) | (xorshifted << ((-rotation) & 31))) & self.MASK_32

    def uniform01(self):
        return self.next_uint32() / 4294967296.0

    def uniform(self, minimum, maximum):
        return minimum + (maximum - minimum) * self.uniform01()

    def integer(self, minimum, maximum):
        return minimum + self.next_uint32() % (maximum - minimum)

    def sign(self):
        return -1.0 if (self.next_uint32() & 1) == 0 else 1.0
