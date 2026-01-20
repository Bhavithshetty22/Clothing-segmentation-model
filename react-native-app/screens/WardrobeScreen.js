import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Image,
  TouchableOpacity,
  RefreshControl,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import axios from 'axios';

const API_BASE_URL = 'http://192.168.1.105:8000';

export default function WardrobeScreen({ navigation }) {
  const [wardrobe, setWardrobe] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    loadWardrobe();
  }, []);

  const loadWardrobe = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/wardrobe/mobile_user`);
      if (response.data.success) {
        setWardrobe(response.data.wardrobe);
      }
    } catch (error) {
      console.error('Error loading wardrobe:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadWardrobe();
  };

  const getCategoryIcon = (category) => {
    const icons = {
      tshirts: 'shirt-outline',
      jeans: 'body-outline',
      shoes: 'footsteps-outline',
      watches: 'time-outline',
      caps: 'baseball-outline',
      bags: 'bag-outline',
    };
    return icons[category] || 'cube-outline';
  };

  const getCategoryColor = (category) => {
    const colors = {
      tshirts: '#007AFF',
      jeans: '#5856D6',
      shoes: '#FF9500',
      watches: '#FF2D55',
      caps: '#34C759',
      bags: '#AF52DE',
    };
    return colors[category] || '#8E8E93';
  };

  const getCategoryName = (category) => {
    const names = {
      tshirts: 'T-Shirts',
      jeans: 'Jeans',
      shoes: 'Shoes',
      watches: 'Watches',
      caps: 'Caps',
      bags: 'Bags',
    };
    return names[category] || category;
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#007AFF" />
          <Text style={styles.loadingText}>Loading wardrobe...</Text>
        </View>
      </SafeAreaView>
    );
  }

  const wardrobeData = wardrobe?.wardrobe || {};
  const totalItems = Object.values(wardrobeData).reduce(
    (sum, items) => sum + (items?.length || 0),
    0
  );

  return (
    <SafeAreaView style={styles.container} edges={['top', 'bottom']}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>My Wardrobe</Text>
        <Text style={styles.headerSubtitle}>{totalItems} items</Text>
      </View>

      <ScrollView
        style={styles.scrollView}
        showsVerticalScrollIndicator={false}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        {totalItems === 0 ? (
          <View style={styles.emptyContainer}>
            <Ionicons name="shirt-outline" size={80} color="#C7C7CC" />
            <Text style={styles.emptyTitle}>Your Wardrobe is Empty</Text>
            <Text style={styles.emptySubtitle}>
              Start adding items by uploading outfit photos
            </Text>
            <TouchableOpacity
              style={styles.emptyButton}
              onPress={() => navigation.navigate('UploadTab')}
            >
              <Ionicons name="add-circle-outline" size={24} color="#007AFF" />
              <Text style={styles.emptyButtonText}>Add Your First Item</Text>
            </TouchableOpacity>
          </View>
        ) : (
          Object.entries(wardrobeData).map(([category, items]) => {
            if (!items || items.length === 0) return null;

            return (
              <View key={category} style={styles.categorySection}>
                <View style={styles.categoryHeader}>
                  <View style={styles.categoryHeaderLeft}>
                    <View
                      style={[
                        styles.categoryIconContainer,
                        { backgroundColor: `${getCategoryColor(category)}20` },
                      ]}
                    >
                      <Ionicons
                        name={getCategoryIcon(category)}
                        size={24}
                        color={getCategoryColor(category)}
                      />
                    </View>
                    <View>
                      <Text style={styles.categoryTitle}>
                        {getCategoryName(category)}
                      </Text>
                      <Text style={styles.categoryCount}>
                        {items.length} {items.length === 1 ? 'item' : 'items'}
                      </Text>
                    </View>
                  </View>
                </View>

                <ScrollView
                  horizontal
                  showsHorizontalScrollIndicator={false}
                  style={styles.itemsScrollView}
                  contentContainerStyle={styles.itemsContainer}
                >
                  {items.map((item, index) => {
                    const imagePath = item.image || item.attributes?.image || '';
                    const imageUrl = imagePath
                      ? `${API_BASE_URL}/static/${imagePath.replace(/\\/g, '/')}`
                      : null;

                    return (
                      <TouchableOpacity
                        key={item.id || index}
                        style={styles.itemCard}
                      >
                        <View style={styles.itemImageContainer}>
                          {imageUrl ? (
                            <Image
                              source={{ uri: imageUrl }}
                              style={styles.itemImage}
                              resizeMode="contain"
                            />
                          ) : (
                            <View style={styles.itemPlaceholder}>
                              <Ionicons
                                name={getCategoryIcon(category)}
                                size={32}
                                color={getCategoryColor(category)}
                              />
                            </View>
                          )}
                        </View>
                        <View style={styles.itemInfo}>
                          {item.color && (
                            <View style={styles.colorBadge}>
                              <View
                                style={[
                                  styles.colorDot,
                                  { backgroundColor: item.color.toLowerCase() },
                                ]}
                              />
                              <Text style={styles.colorText}>{item.color}</Text>
                            </View>
                          )}
                          {item.pattern && (
                            <Text style={styles.patternText} numberOfLines={1}>
                              {item.pattern}
                            </Text>
                          )}
                        </View>
                      </TouchableOpacity>
                    );
                  })}
                </ScrollView>
              </View>
            );
          })
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F2F2F7',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    marginTop: 16,
    fontSize: 17,
    color: '#8E8E93',
  },
  header: {
    backgroundColor: '#FFFFFF',
    paddingHorizontal: 20,
    paddingTop: 16,
    paddingBottom: 20,
    borderBottomWidth: 0.5,
    borderBottomColor: '#C6C6C8',
  },
  headerTitle: {
    fontSize: 34,
    fontWeight: '700',
    color: '#000000',
    marginBottom: 4,
  },
  headerSubtitle: {
    fontSize: 17,
    color: '#8E8E93',
  },
  scrollView: {
    flex: 1,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 32,
    marginTop: 100,
  },
  emptyTitle: {
    fontSize: 22,
    fontWeight: '700',
    color: '#000000',
    marginTop: 24,
    marginBottom: 8,
  },
  emptySubtitle: {
    fontSize: 17,
    color: '#8E8E93',
    textAlign: 'center',
    marginBottom: 32,
  },
  emptyButton: {
    flexDirection: 'row',
    alignItems: 'center',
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
  emptyButtonText: {
    fontSize: 17,
    fontWeight: '600',
    color: '#007AFF',
  },
  categorySection: {
    marginTop: 24,
  },
  categoryHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    marginBottom: 12,
  },
  categoryHeaderLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  categoryIconContainer: {
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
  },
  categoryTitle: {
    fontSize: 22,
    fontWeight: '700',
    color: '#000000',
  },
  categoryCount: {
    fontSize: 15,
    color: '#8E8E93',
    marginTop: 2,
  },
  itemsScrollView: {
    marginLeft: 20,
  },
  itemsContainer: {
    paddingRight: 20,
    gap: 12,
  },
  itemCard: {
    width: 140,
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
  itemInfo: {
    padding: 12,
  },
  colorBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    marginBottom: 4,
  },
  colorDot: {
    width: 12,
    height: 12,
    borderRadius: 6,
  },
  colorText: {
    fontSize: 13,
    color: '#000000',
    fontWeight: '500',
  },
  patternText: {
    fontSize: 13,
    color: '#8E8E93',
  },
});
