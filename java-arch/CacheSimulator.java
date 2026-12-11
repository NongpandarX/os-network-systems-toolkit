import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Computer Architecture (CP351004) & OOP (CP351003):
 * N-Way Set-Associative CPU Cache Simulator with LRU replacement policy
 * and Binary/Hex/IEEE-754 bit inspection utilities.
 */
public class CacheSimulator {
    private final int numSets;
    private final int associativity;
    private final int blockSizeBytes;
    private final int offsetBits;
    private final int indexBits;
    private final LinkedHashMap<Long, Boolean>[] sets;

    private long hits = 0;
    private long misses = 0;

    @SuppressWarnings("unchecked")
    public CacheSimulator(int cacheSizeBytes, int blockSizeBytes, int associativity) {
        if (cacheSizeBytes <= 0 || blockSizeBytes <= 0 || associativity <= 0) {
            throw new IllegalArgumentException("Cache parameters must be positive.");
        }
        int totalBlocks = cacheSizeBytes / blockSizeBytes;
        this.numSets = totalBlocks / associativity;
        if (numSets <= 0) {
            throw new IllegalArgumentException("Invalid cache geometry.");
        }
        this.associativity = associativity;
        this.blockSizeBytes = blockSizeBytes;
        this.offsetBits = Integer.numberOfTrailingZeros(blockSizeBytes);
        this.indexBits = Integer.numberOfTrailingZeros(numSets);
        this.sets = new LinkedHashMap[numSets];

        for (int i = 0; i < numSets; i++) {
            final int maxEntries = associativity;
            this.sets[i] = new LinkedHashMap<Long, Boolean>(associativity, 0.75f, true) {
                @Override
                protected boolean removeEldestEntry(Map.Entry<Long, Boolean> eldest) {
                    return size() > maxEntries;
                }
            };
        }
    }

    public boolean accessAddress(long memoryAddress) {
        long blockAddress = memoryAddress >>> offsetBits;
        int setIndex = (int) (blockAddress & (numSets - 1));
        long tag = blockAddress >>> indexBits;

        LinkedHashMap<Long, Boolean> set = sets[setIndex];
        if (set.containsKey(tag)) {
            set.get(tag); // touch for LRU ordering
            hits++;
            return true;
        }
        misses++;
        set.put(tag, Boolean.TRUE);
        return false;
    }

    public double getHitRate() {
        long total = hits + misses;
        return total == 0 ? 0.0 : (double) hits / total;
    }

    public static String toIeee754Binary(float value) {
        int bits = Float.floatToIntBits(value);
        String raw = String.format("%32s", Integer.toBinaryString(bits)).replace(' ', '0');
        return raw.substring(0, 1) + " " + raw.substring(1, 9) + " " + raw.substring(9);
    }

    public static void main(String[] args) {
        // 4-set, 2-way set-associative cache, 16-byte blocks (128 bytes total)
        CacheSimulator cache = new CacheSimulator(128, 16, 2);
        long[] trace = {0x00, 0x04, 0x08, 0x40, 0x80, 0x00, 0x40, 0x04};
        for (long addr : trace) {
            cache.accessAddress(addr);
        }

        double hitRate = cache.getHitRate();
        String ieee = toIeee754Binary(-12.5f);
        System.out.printf("Cache Hits=%d, Misses=%d, HitRate=%.2f%%%n", cache.hits, cache.misses, hitRate * 100);
        System.out.println("IEEE-754 (-12.5f): " + ieee);

        if (args.length > 0 && args[0].equals("--test")) {
            if (cache.hits != 3 || cache.misses != 5) {
                throw new AssertionError("Expected 3 hits and 5 misses, got hits=" + cache.hits + ", misses=" + cache.misses);
            }
            if (!ieee.equals("1 10000010 10010000000000000000000")) {
                throw new AssertionError("Unexpected IEEE-754 encoding: " + ieee);
            }
            System.out.println("All Java Architecture tests PASSED.");
        }
    }
}
