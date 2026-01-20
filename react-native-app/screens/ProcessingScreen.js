import React, { useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';

export default function ProcessingScreen({ route, navigation }) {
  const { imageUri } = route.params || {};

  useEffect(() => {
    // This screen is shown while processing
    // The actual processing happens in UploadScreen
    // Navigation to Results happens automatically
  }, []);

  return (
    <SafeAreaView style={styles.container} edges={['top', 'bottom']}>
      <View style={styles.content}>
        <View style={styles.iconContainer}>
          <Ionicons name="sparkles" size={80} color="#007AFF" />
        </View>
        
        <Text style={styles.title}>Processing Your Outfit</Text>
        <Text style={styles.subtitle}>
          Detecting clothing items and adding them to your wardrobe...
        </Text>

        <ActivityIndicator size="large" color="#007AFF" style={styles.loader} />

        <View style={styles.stepsContainer}>
          <View style={styles.step}>
            <Ionicons name="checkmark-circle" size={24} color="#34C759" />
            <Text style={styles.stepText}>Image uploaded</Text>
          </View>
          <View style={styles.step}>
            <ActivityIndicator size="small" color="#007AFF" />
            <Text style={styles.stepText}>Detecting items</Text>
          </View>
          <View style={styles.step}>
            <Ionicons name="ellipse-outline" size={24} color="#C7C7CC" />
            <Text style={[styles.stepText, styles.stepTextPending]}>Segmenting clothing</Text>
          </View>
          <View style={styles.step}>
            <Ionicons name="ellipse-outline" size={24} color="#C7C7CC" />
            <Text style={[styles.stepText, styles.stepTextPending]}>Adding to wardrobe</Text>
          </View>
        </View>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  content: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 32,
  },
  iconContainer: {
    marginBottom: 32,
  },
  title: {
    fontSize: 28,
    fontWeight: '700',
    color: '#000000',
    marginBottom: 12,
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 17,
    color: '#8E8E93',
    textAlign: 'center',
    marginBottom: 48,
    lineHeight: 22,
  },
  loader: {
    marginBottom: 48,
  },
  stepsContainer: {
    width: '100%',
    gap: 20,
  },
  step: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  stepText: {
    fontSize: 17,
    color: '#000000',
    fontWeight: '500',
  },
  stepTextPending: {
    color: '#8E8E93',
  },
});
