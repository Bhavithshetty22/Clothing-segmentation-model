import React from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Image,
  TouchableOpacity,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';

const API_BASE_URL = 'http://192.168.1.105:8000';

export default function ResultsScreen({ route, navigation }) {
  const { results, originalImage } = route.params || {};

  if (!results) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.errorContainer}>
          <Ionicons name="alert-circle-outline" size={64} color="#FF3B30" />
          <Text style={styles.errorText}>No results available</Text>
        </View>
      </SafeAreaView>
    );
  }

  const { items = [], detections = {}, items_added = 0 } = results;

  const getCategoryIcon = (category) => {
    const icons = {
      tshirt: 'shirt-outline',
      jeans: 'body-outline',
      shoes: 'footsteps-outline',
      watch: 'time-outline',
      cap: 'baseball-outline',
      bag: 'bag-outline',
    };
    return icons[category] || 'cube-outline';
  };

  const getCategoryColor = (category) => {
    const colors = {
      tshirt: '#007AFF',
      jeans: '#5856D6',
      shoes: '#FF9500',
      watch: '#FF2D55',
      cap: '#34C759',
      bag: '#AF52DE',
    };
    return colors[category] || '#8E8E93';
  };

  return (
    <SafeAreaView style={styles.container} edges={['top', 'bottom']}>
      <ScrollView style={styles.scrollView} showsVerticalScrollIndicator={false}>
        {/* Success Header */}
        <View style={styles.successHeader}>
          <View style={styles.successIcon}>
            <Ionicons name="checkmark-circle" size={64} color="#34C759" />
          </View>
          <Text style={styles.successTitle}>Items Added Successfully!</Text>
          <Text style={styles.successSubtitle}>
            {items_added} {items_added === 1 ? 'item' : 'items'} added to your wardrobe
          </Text>
        </View>

        {/* Detection Summary */}
        {Object.keys(detections).length > 0 && (
          <View style={styles.summaryCard}>
            <Text style={styles.sectionTitle}>Detection Summary</Text>
            <View style={styles.detectionGrid}>
              {Object.entries(detections).map(([category, count]) => (
                <View key={category} style={styles.detectionBadge}>
                  <Ionicons
                    name={getCategoryIcon(category)}
                    size={20}
                    color={getCategoryColor(category)}
                  />
                  <Text style={styles.detectionText}>
                    {category}: {count}
                  </Text>
                </View>
              ))}
            </View>
          </View>
        )}

        {/* Items Grid */}
        {items.length > 0 && (
          <View style={styles.itemsSection}>
            <Text style={styles.sectionTitle}>Detected Items</Text>
            <View style={styles.itemsGrid}>
              {items.map((item, index) => (
                <View key={index} style={styles.itemCard}>
                  <View style={styles.itemImageContainer}>
                    {item.image_url ? (
                      <Image
                        source={{ uri: item.image_url }}
                        style={styles.itemImage}
                        resizeMode="contain"
                      />
                    ) : (
                      <View style={styles.itemPlaceholder}>
                        <Ionicons
                          name={getCategoryIcon(item.category)}
                          size={32}
                          color={getCategoryColor(item.category)}
                        />
                      </View>
                    )}
                    <View
                      style={[
                        styles.categoryBadge,
                        { backgroundColor: getCategoryColor(item.category) },
                      ]}
                    >
                      <Ionicons
                        name={getCategoryIcon(item.category)}
                        size={16}
                        color="#FFFFFF"
                      />
                    </View>
                  </View>
                  <View style={styles.itemInfo}>
                    <Text style={styles.itemCategory}>
                      {item.category.charAt(0).toUpperCase() + item.category.slice(1)}
                    </Text>
                    {item.attributes?.color && (
                      <View style={styles.attributeRow}>
                        <Ionicons name="color-palette-outline" size={14} color="#8E8E93" />
                        <Text style={styles.attributeText}>
                          {item.attributes.color.color || 'Unknown'}
                        </Text>
                      </View>
                    )}
                    {item.attributes?.pattern && (
                      <View style={styles.attributeRow}>
                        <Ionicons name="grid-outline" size={14} color="#8E8E93" />
                        <Text style={styles.attributeText}>
                          {item.attributes.pattern.pattern || 'Unknown'}
                        </Text>
                      </View>
                    )}
                  </View>
                </View>
              ))}
            </View>
          </View>
        )}

        {/* Action Buttons */}
        <View style={styles.actionsContainer}>
          <TouchableOpacity
            style={styles.actionButton}
            onPress={() => navigation.navigate('Wardrobe')}
          >
            <Ionicons name="shirt-outline" size={24} color="#007AFF" />
            <Text style={styles.actionButtonText}>View Wardrobe</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[styles.actionButton, styles.secondaryActionButton]}
            onPress={() => navigation.navigate('Upload')}
          >
            <Ionicons name="add-circle-outline" size={24} color="#007AFF" />
            <Text style={styles.actionButtonText}>Add More Items</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F2F2F7',
  },
  scrollView: {
    flex: 1,
  },
  errorContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  errorText: {
    marginTop: 16,
    fontSize: 17,
    color: '#8E8E93',
  },
  successHeader: {
    alignItems: 'center',
    paddingVertical: 32,
    paddingHorizontal: 20,
    backgroundColor: '#FFFFFF',
  },
  successIcon: {
    marginBottom: 16,
  },
  successTitle: {
    fontSize: 28,
    fontWeight: '700',
    color: '#000000',
    marginBottom: 8,
    textAlign: 'center',
  },
  successSubtitle: {
    fontSize: 17,
    color: '#8E8E93',
    textAlign: 'center',
  },
  summaryCard: {
    backgroundColor: '#FFFFFF',
    marginHorizontal: 16,
    marginTop: 16,
    marginBottom: 8,
    borderRadius: 16,
    padding: 20,
  },
  sectionTitle: {
    fontSize: 22,
    fontWeight: '700',
    color: '#000000',
    marginBottom: 16,
  },
  detectionGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
  },
  detectionBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#F2F2F7',
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 20,
    gap: 8,
  },
  detectionText: {
    fontSize: 15,
    fontWeight: '600',
    color: '#000000',
  },
  itemsSection: {
    paddingHorizontal: 16,
    paddingTop: 24,
    paddingBottom: 8,
  },
  itemsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
    marginTop: 12,
  },
  itemCard: {
    width: '47%',
    backgroundColor: '#FFFFFF',
    borderRadius: 16,
    overflow: 'hidden',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  itemImageContainer: {
    width: '100%',
    height: 180,
    backgroundColor: '#F2F2F7',
    position: 'relative',
  },
  itemImage: {
    width: '100%',
    height: '100%',
  },
  itemPlaceholder: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  categoryBadge: {
    position: 'absolute',
    top: 8,
    right: 8,
    width: 32,
    height: 32,
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
  },
  itemInfo: {
    padding: 12,
  },
  itemCategory: {
    fontSize: 17,
    fontWeight: '600',
    color: '#000000',
    marginBottom: 8,
  },
  attributeRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    marginTop: 4,
  },
  attributeText: {
    fontSize: 13,
    color: '#8E8E93',
  },
  actionsContainer: {
    padding: 16,
    gap: 12,
    marginBottom: 32,
  },
  actionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#FFFFFF',
    paddingVertical: 16,
    paddingHorizontal: 24,
    borderRadius: 12,
    gap: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 2,
  },
  secondaryActionButton: {
    backgroundColor: '#F2F2F7',
  },
  actionButtonText: {
    fontSize: 17,
    fontWeight: '600',
    color: '#007AFF',
  },
});
